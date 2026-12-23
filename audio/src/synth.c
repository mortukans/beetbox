// Beetbox synth core. All hot loops live here; Python only decides what to play.
// gcc -O3 -ffast-math -shared -fPIC synth.c -lm -o libsynth.so
// Everything is deterministic: no global state, no time, no rand(). Sample rate is 44100 unless passed.
#include <math.h>
#include <stdlib.h>
#include <string.h>
#define SR 44100.0
#define PI 3.14159265358979323846
typedef double d;
static inline d clampd(d x, d a, d b) { return x < a ? a : (x > b ? b : x); }
// Pade tanh, exact enough for saturation, monotone inside the clamp
static inline d tanh_f(d x) { x = clampd(x, -3.0, 3.0); d x2 = x * x; return x * (27.0 + x2) / (27.0 + 9.0 * x2); }

// ---------- oscillators ----------
// Band-limited single-cycle table (size samples + 3 guard), 4-point Hermite interpolation.
// freq is per sample (Hz), so vibrato, glides and drift are free. Returns the end phase.
d wt_osc(const d *freq, int n, d phase, const d *tab, int size, d *out) {
    for (int i = 0; i < n; i++) {
        d p = phase * size; int k = (int)p; d f = p - k;
        const d *t = tab + k;               // tab[0] is the sample before cycle start
        d y0 = t[0], y1 = t[1], y2 = t[2], y3 = t[3];
        d c1 = 0.5 * (y2 - y0), c2 = y0 - 2.5 * y1 + 2 * y2 - 0.5 * y3, c3 = 0.5 * (y3 - y0) + 1.5 * (y1 - y2);
        out[i] = ((c3 * f + c2) * f + c1) * f + y1;
        phase += freq[i] / SR; phase -= floor(phase);
    }
    return phase;
}
// Phase-modulated sine operator with feedback; mod in radians (may be NULL)
void pm_op(const d *freq, const d *mod, d fb, d phase, int n, d *out) {
    d p = phase, z1 = 0, z2 = 0;
    for (int i = 0; i < n; i++) {
        d m = (mod ? mod[i] : 0.0) + fb * 0.5 * (z1 + z2);
        d y = sin(2 * PI * p + m);
        z2 = z1; z1 = y; out[i] = y;
        p += freq[i] / SR; p -= floor(p);
    }
}
// ---------- filters ----------
// Zavalishin TPT state-variable filter, cutoff per sample. mode 0 lp, 1 bp (unity peak), 2 hp, 3 notch
void svf(const d *in, const d *cut, d q, int mode, int n, d *out) {
    d s1 = 0, s2 = 0, k = 1.0 / q;
    for (int i = 0; i < n; i++) {
        d g = tan(PI * clampd(cut[i], 10.0, 20000.0) / SR), a1 = 1.0 / (1.0 + g * (g + k));
        d v3 = in[i] - s2, v1 = a1 * (s1 + g * v3), v2 = s2 + g * v1;
        s1 = 2 * v1 - s1; s2 = 2 * v2 - s2;
        out[i] = mode == 0 ? v2 : mode == 1 ? k * v1 : mode == 2 ? in[i] - k * v1 - v2 : in[i] - k * v1;
    }
}
// Four-pole transistor-ladder model, tanh in every stage, 2x oversampled, bass-compensated resonance
void ladder(const d *in, const d *cut, const d *res, d drive, int n, d *out) {
    d s[4] = {0, 0, 0, 0}, last = 0, prev = 0;
    for (int i = 0; i < n; i++) {
        d y = 0;
        for (int o = 0; o < 2; o++) {
            d x = o == 0 ? 0.5 * (prev + in[i]) : in[i];
            d g = 1.0 - exp(-2 * PI * clampd(cut[i], 16.0, 17000.0) / (2 * SR));
            d r = 4.0 * res[i];
            d u = tanh_f(drive * (x * (1.0 + 0.5 * r)) - r * last);
            for (int k = 0; k < 4; k++) { s[k] += g * (u - tanh_f(s[k])); u = tanh_f(s[k]); }
            last = 0.5 * (u + last);       // half-sample feedback delay
            y += 0.5 * u;
        }
        prev = in[i]; out[i] = y / drive;
    }
}
// Parallel formant bank: nf resonators with per-sample frequency, bandwidth and gain (row-major nf x n)
void formants(const d *in, const d *F, const d *B, const d *A, int nf, int n, d *out) {
    memset(out, 0, sizeof(d) * n);
    for (int f = 0; f < nf; f++) {
        d s1 = 0, s2 = 0; d sign = (f & 1) ? -1.0 : 1.0;   // alternate signs keep valleys between formants shallow
        for (int i = 0; i < n; i++) {
            d fr = clampd(F[f * n + i], 60.0, 16000.0);
            d g = tan(PI * fr / SR), k = B[f * n + i] / fr, a1 = 1.0 / (1.0 + g * (g + k));
            d v3 = in[i] - s2, v1 = a1 * (s1 + g * v3), v2 = s2 + g * v1;
            s1 = 2 * v1 - s1; s2 = 2 * v2 - s2;
            out[i] += sign * A[f * n + i] * k * v1;
        }
    }
}
// ---------- plucked string ----------
// Karplus-Strong with pick position, loss filter, stiffness allpass and per-sample pitch
void pluck(const d *freq, const d *exc, int nexc, d damp, d t60, d stiff, d pick, int n, d *out) {
    int size = 4096, mask = size - 1; d *buf = calloc(size, sizeof(d)); int w = 0;
    d lp = 0, ap1x = 0, ap1y = 0, dcx = 0, dcy = 0;
    d f0 = freq[0]; int pd = (int)(pick * SR / f0); if (pd < 1) pd = 1;
    for (int i = 0; i < n; i++) {
        d f = freq[i], period = SR / f;
        d g = pow(10.0, -3.0 / (t60 * f));
        d del = period - damp / (1 - damp + 1e-9) * 1.0 - 1.0 * (1 - stiff) / (1 + stiff);   // loop filter + allpass delay
        del += SR * 3.51 / (2 * PI * f * f);   // phase lead of the DC blocker inside the loop
        if (del < 3) del = 3;
        d rp = (d)w - del; int k = (int)floor(rp); d fr = rp - k;
        d y0 = buf[(k - 1) & mask], y1 = buf[k & mask], y2 = buf[(k + 1) & mask], y3 = buf[(k + 2) & mask];
        d c1 = 0.5 * (y2 - y0), c2 = y0 - 2.5 * y1 + 2 * y2 - 0.5 * y3, c3 = 0.5 * (y3 - y0) + 1.5 * (y1 - y2);
        d y = ((c3 * fr + c2) * fr + c1) * fr + y1;
        lp = (1 - damp) * y + damp * lp;
        d a = stiff * lp + ap1x - stiff * ap1y; ap1x = lp; ap1y = a;
        d e = (i < nexc ? exc[i] : 0.0) - (i >= pd && i - pd < nexc ? 0.9 * exc[i - pd] : 0.0);
        d v = g * a + e;
        dcy = v - dcx + 0.9995 * dcy; dcx = v;
        buf[w & mask] = dcy; w = (w + 1);
        if (w > (1 << 28)) w &= mask;
        out[i] = y;
    }
    free(buf);
}
// Bank of decaying sine modes: struck wood, bells, metal, bodies
void modes(const d *fr, const d *t60, const d *amp, const d *ph, int m, int n, d *out) {
    memset(out, 0, sizeof(d) * n);
    for (int k = 0; k < m; k++) {
        if (fr[k] > 0.47 * SR) continue;
        d w = 2 * PI * fr[k] / SR, r = pow(10.0, -3.0 / (t60[k] * SR));
        d a = 2 * r * cos(w), b = -r * r, y1 = amp[k] * sin(ph[k]), y2;
        d y0n = amp[k] * r * sin(w + ph[k]); y2 = y1; y1 = y0n; out[0] += y2; if (n > 1) out[1] += y1;
        for (int i = 2; i < n; i++) { d y = a * y1 + b * y2; y2 = y1; y1 = y; out[i] += y; }
    }
}
// ---------- time effects; LFO phases are integer cycles per loop so that the result is periodic ----------
static inline d rd(const d *b, int mask, d pos) {
    int k = (int)floor(pos); d f = pos - k;
    d y0 = b[(k - 1) & mask], y1 = b[k & mask], y2 = b[(k + 1) & mask], y3 = b[(k + 2) & mask];
    d c1 = 0.5 * (y2 - y0), c2 = y0 - 2.5 * y1 + 2 * y2 - 0.5 * y3, c3 = 0.5 * (y3 - y0) + 1.5 * (y1 - y2);
    return ((c3 * f + c2) * f + c1) * f + y1;
}
// Two-in two-out chorus, `voices` taps per side. ms in milliseconds.
void chorus(const d *inL, const d *inR, d *oL, d *oR, int n, int loop, d cycles, d base_ms, d depth_ms, int voices, d mix) {
    int size = 8192, mask = size - 1; d *bl = calloc(size, sizeof(d)), *br = calloc(size, sizeof(d));
    for (int i = 0; i < n; i++) {
        bl[i & mask] = inL[i]; br[i & mask] = inR[i];
        d a = 0, b = 0, w = 2 * PI * cycles * (d)(i % loop) / loop;
        for (int v = 0; v < voices; v++) {
            d ph = 2 * PI * v / voices;
            d dl = (base_ms * (1 + 0.23 * v) + depth_ms * (0.5 + 0.5 * sin(w + ph))) * SR / 1000;
            d dr = (base_ms * (1.07 + 0.21 * v) + depth_ms * (0.5 + 0.5 * sin(w + ph + PI * 0.55))) * SR / 1000;
            a += rd(bl, mask, i - dl - 2); b += rd(br, mask, i - dr - 2);
        }
        d g = mix / sqrt((d)voices);
        oL[i] = inL[i] * (1 - 0.4 * mix) + g * a; oR[i] = inR[i] * (1 - 0.4 * mix) + g * b;
    }
    free(bl); free(br);
}
// Tape wow and flutter: whole signal through a modulated delay
void wow(const d *in, d *out, int n, int loop, d c1, d ms1, d c2, d ms2) {
    int size = 8192, mask = size - 1; d *b = calloc(size, sizeof(d));
    for (int i = 0; i < n; i++) {
        b[i & mask] = in[i]; d t = 2 * PI * (d)(i % loop) / loop;
        d dl = (ms1 * (1 + sin(c1 * t)) + ms2 * (1 + sin(c2 * t + 1.3))) * SR / 1000 + 3;
        out[i] = rd(b, mask, i - dl);
    }
    free(b);
}
// Tempo delay, feedback through a band-pass-ish loop; pingpong crosses channels
void delay_fx(const d *inL, const d *inR, d *oL, d *oR, int n, int tL, int tR, d fb, d lpc, d hpc, int ping) {
    d *bl = calloc(n + 1, sizeof(d)), *br = calloc(n + 1, sizeof(d));
    d la = 0, lb = 0, ha = 0, hb = 0; d gl = 1 - exp(-2 * PI * lpc / SR), gh = 1 - exp(-2 * PI * hpc / SR);
    for (int i = 0; i < n; i++) {
        d a = i >= tL ? bl[i - tL] : 0, b = i >= tR ? br[i - tR] : 0;
        la += gl * (a - la); lb += gl * (b - lb); ha += gh * (la - ha); hb += gh * (lb - hb);
        d fa = la - ha, fbk = lb - hb;
        if (ping) { bl[i] = 0.5 * (inL[i] + inR[i]) + fb * fbk; br[i] = fb * fa + 0.0; bl[i] = tanh_f(bl[i]); oL[i] = fa; oR[i] = fbk;
        } else { bl[i] = tanh_f(inL[i] + fb * fa); br[i] = tanh_f(inR[i] + fb * fbk); oL[i] = fa; oR[i] = fbk; }
    }
    free(bl); free(br);
}
// 8-line FDN reverb: 4 diffusers per side, Hadamard mixing, damping + low cut in the loop, gentle modulation.
void fdn(const d *inL, const d *inR, d *oL, d *oR, int n, int loop, d size, d t60, d damp_hz, d low_hz, d pre_ms, d mod) {
    static const int L0[8] = {1123, 1327, 1559, 1777, 2003, 2251, 2503, 2797};
    static const int AP[8] = {142, 107, 379, 277, 151, 113, 389, 263};
    static const int CY[8] = {5, 7, 6, 9, 8, 11, 10, 13};
    int bs = 16384, mask = bs - 1; d *b[8], *ap[8]; d lp[8] = {0}, hp[8] = {0}, g[8]; int len[8];
    int pre = (int)(pre_ms * SR / 1000);
    for (int k = 0; k < 8; k++) {
        b[k] = calloc(bs, sizeof(d)); ap[k] = calloc(1024, sizeof(d));
        len[k] = (int)(L0[k] * size); g[k] = pow(10.0, -3.0 * len[k] / (t60 * SR));
    }
    d cd = 1 - exp(-2 * PI * damp_hz / SR), cl = 1 - exp(-2 * PI * low_hz / SR);
    for (int i = 0; i < n; i++) {
        d x[2] = {i >= pre ? inL[i - pre] : 0, i >= pre ? inR[i - pre] : 0};
        for (int s = 0; s < 2; s++) for (int k = 0; k < 4; k++) {
            d *a = ap[s * 4 + k]; int dl = AP[s * 4 + k]; d c = k < 2 ? 0.72 : 0.6;
            d z = a[(i - dl) & 1023], v = x[s] - c * z; a[i & 1023] = v; x[s] = z + c * v;
        }
        d y[8]; d t = 2 * PI * (d)(i % loop) / loop;
        for (int k = 0; k < 8; k++) {
            d m = mod * sin(CY[k] * t + k);
            d v = rd(b[k], mask, i - len[k] - mod - 2 - m);
            lp[k] += cd * (v - lp[k]); hp[k] += cl * (lp[k] - hp[k]); y[k] = (lp[k] - hp[k]) * g[k];
        }
        oL[i] = 0.35 * (y[0] - y[2] + y[4] - y[6]); oR[i] = 0.35 * (y[1] - y[3] + y[5] - y[7]);
        d h[8]; memcpy(h, y, sizeof(h));
        for (int st = 1; st < 8; st <<= 1) for (int k = 0; k < 8; k++) if (!(k & st)) { d a = h[k], c = h[k | st]; h[k] = a + c; h[k | st] = a - c; }
        for (int k = 0; k < 8; k++) b[k][i & mask] = h[k] * 0.35355339 + x[k & 1] * ((k & 2) ? -1 : 1);
    }
    for (int k = 0; k < 8; k++) { free(b[k]); free(ap[k]); }
}
// ---------- dynamics ----------
// Feed-forward compressor, stereo linked, soft knee, returns max gain reduction in dB
d comp(d *l, d *r, int n, d thr, d ratio, d knee, d att_ms, d rel_ms, d makeup) {
    d env = -120, ca = exp(-1.0 / (att_ms * SR / 1000)), cr = exp(-1.0 / (rel_ms * SR / 1000)), mg = 0, gr = 0; (void)env;
    for (int i = 0; i < n; i++) {
        d p = fabs(l[i]); if (r && fabs(r[i]) > p) p = fabs(r[i]);
        d lv = 20 * log10(p + 1e-9), o = lv - thr, t;
        if (2 * o < -knee) t = 0; else if (2 * o > knee) t = o * (1 - 1 / ratio); else t = (1 - 1 / ratio) * (o + knee / 2) * (o + knee / 2) / (2 * knee);
        d c = t > gr ? ca : cr; gr = c * gr + (1 - c) * t; if (gr > mg) mg = gr;
        d g = pow(10.0, (makeup - gr) / 20); l[i] *= g; if (r) r[i] *= g;
    }
    return mg;
}
// Look-ahead peak limiter on two channels
d limiter(d *l, d *r, int n, d ceil_, int look, d rel_ms) {
    d *pk = malloc(sizeof(d) * n), *g = malloc(sizeof(d) * n), mg = 1, cr = exp(-1.0 / (rel_ms * SR / 1000));
    for (int i = 0; i < n; i++) { d p = fabs(l[i]) > fabs(r[i]) ? fabs(l[i]) : fabs(r[i]); pk[i] = p > ceil_ ? ceil_ / p : 1.0; }
    // sliding minimum via monotone queue
    int *q = malloc(sizeof(int) * n), h = 0, t = 0;
    for (int i = 0, j = 0; i < n; i++) {
        while (j < n && j <= i + look) { while (t > h && pk[q[t - 1]] >= pk[j]) t--; q[t++] = j; j++; }
        while (q[h] < i - 0) h++;
        g[i] = pk[q[h]];
    }
    d e = 1, sm = 1, ca = exp(-4.0 / look);
    for (int i = 0; i < n; i++) {
        e = g[i] < e ? g[i] : 1 - cr * (1 - e) ; if (e > g[i]) e = g[i];
        sm = e < sm ? ca * sm + (1 - ca) * e : e; if (sm > pk[i]) sm = pk[i];
        if (sm < mg) mg = sm; l[i] *= sm; r[i] *= sm;
    }
    free(pk); free(g); free(q); return mg;
}
// One-pole smoother for control curves
void smooth(d *x, int n, d ms) { d c = 1 - exp(-1.0 / (ms * SR / 1000)), y = x[0]; for (int i = 0; i < n; i++) { y += c * (x[i] - y); x[i] = y; } }
