# Everything the build machine needs. Run `make` for the list.
SCHEME      := Beetbox
PROJECT     := Beetbox.xcodeproj
SIMULATOR   ?= iPhone 17 Pro
DESTINATION := platform=iOS Simulator,name=$(SIMULATOR)
RESULTS     := build/Tests.xcresult

.PHONY: help generate build test core-test ui-test screenshots check archive clean

help:
	@echo "make generate     project.yml -> Beetbox.xcodeproj (needs: brew install xcodegen)"
	@echo "make build        debug build for the simulator"
	@echo "make core-test    logic tests on the Mac, a few seconds"
	@echo "make test         core tests, then unit and UI tests in the simulator"
	@echo "make screenshots  store screenshots into ./Screenshots (SIMULATOR='iPhone 17 Pro Max' for the store size)"
	@echo "make check        string, asset and fixture checks"
	@echo "make archive      release archive for App Store Connect (needs a Team ID)"

generate:
	xcodegen generate

build: generate
	xcodebuild -project $(PROJECT) -scheme $(SCHEME) -destination '$(DESTINATION)' -configuration Debug build

core-test:
	cd Core && swift test

test: core-test generate
	rm -rf $(RESULTS)
	xcodebuild -project $(PROJECT) -scheme $(SCHEME) -destination '$(DESTINATION)' -resultBundlePath $(RESULTS) test

ui-test: generate
	xcodebuild -project $(PROJECT) -scheme $(SCHEME) -destination '$(DESTINATION)' -only-testing:BeetboxUITests test

screenshots: generate
	rm -rf build/Shots.xcresult Screenshots
	xcodebuild -project $(PROJECT) -scheme $(SCHEME) -destination '$(DESTINATION)' \
		-only-testing:BeetboxUITests/ScreenshotTests -resultBundlePath build/Shots.xcresult test
	xcrun xcresulttool export attachments --path build/Shots.xcresult --output-path Screenshots
	python3 tools/name_screenshots.py Screenshots

check:
	python3 tools/check_strings.py
	python3 tools/check_assets.py
	python3 tools/check_sound.py
	python3 reference/make_fixtures.py

archive: generate
	xcodebuild -project $(PROJECT) -scheme $(SCHEME) -destination 'generic/platform=iOS' -configuration Release \
		-archivePath build/Beetbox.xcarchive archive

clean:
	rm -rf build DerivedData Screenshots $(PROJECT)
