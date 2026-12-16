# Changelog

## [2.0.0](https://github.com/mla157/hacs-obienergytracker-integration/compare/obi_energy_tracker-1.8.0...obi_energy_tracker-2.0.0) (2026-12-16)


### ⚠ BREAKING CHANGES

* support multiple bridges/sensors in one OBI account

### Features

* support multiple bridges/sensors in one OBI account ([91febf8](https://github.com/mla157/hacs-obienergytracker-integration/commit/91febf817044f535437aed1a5113904ba73c6f71))


### Bug Fixes

* start re-authentication when the OBI session is rejected ([b3a0899](https://github.com/mla157/hacs-obienergytracker-integration/commit/b3a08998601e4538f4c045f6208beda7c2b5293c))
* start re-authentication when the OBI session is rejected ([#69](https://github.com/mla157/hacs-obienergytracker-integration/issues/69)) ([cad4f67](https://github.com/mla157/hacs-obienergytracker-integration/commit/cad4f677aa5bdfba58107f40930a846d44dfc515))

## [1.8.0](https://github.com/mla157/hacs-obienergytracker-integration/compare/obi_energy_tracker-1.7.4...obi_energy_tracker-1.8.0) (2026-12-11)


### Features

* add brand logos and SVG mark for improved visual identity ([1010546](https://github.com/mla157/hacs-obienergytracker-integration/commit/1010546ad5899dc56a8a96658c42d875908d36ef))

## [1.7.4](https://github.com/mla157/hacs-obienergytracker-integration/compare/obi_energy_tracker-1.7.3...obi_energy_tracker-1.7.4) (2026-12-09)


### Bug Fixes

* link the sensor puck to the bridge via via_device_id ([23b7bc7](https://github.com/mla157/hacs-obienergytracker-integration/commit/23b7bc780444624fc9a361d481b80547877faadf))
* link the sensor puck to the bridge via via_device_id ([dd667d8](https://github.com/mla157/hacs-obienergytracker-integration/commit/dd667d83b775cf72b3b76b5f663b560f007a6d59))

## [1.7.3](https://github.com/mla157/hacs-obienergytracker-integration/compare/obi_energy_tracker-1.7.2...obi_energy_tracker-1.7.3) (2026-12-08)


### Bug Fixes

* release config ([817e7a5](https://github.com/mla157/hacs-obienergytracker-integration/commit/817e7a5e21f92bc7c6a6494f5729dab9985928bf))

## [1.7.2](https://github.com/mla157/hacs-obienergytracker-integration/compare/obi_energy_tracker-1.7.1...obi_energy_tracker-1.7.2) (2026-10-31)


### Bug Fixes

* **coordinator:** Refactor statistics computation and improve data handling ([29f3a7d](https://github.com/mla157/hacs-obienergytracker-integration/commit/29f3a7df043632ea6bb0ef00d97dcc4ac8eec850))

## [1.7.1](https://github.com/mla157/hacs-obienergytracker-integration/compare/obi_energy_tracker-1.7.0...obi_energy_tracker-1.7.1) (2026-10-31)


### Bug Fixes

* **api,coordinator,live,sensor:** Add Origin header and fix price unit conversion ([5e60e7b](https://github.com/mla157/hacs-obienergytracker-integration/commit/5e60e7b0895952d286c9f3c4b2b6818dadb2f55e))

## [1.7.0](https://github.com/mla157/hacs-obienergytracker-integration/compare/obi_energy_tracker-1.6.0...obi_energy_tracker-1.7.0) (2026-10-30)


### Features

* Add badges for Home Assistant Community Store and integration visibility ([f9805fe](https://github.com/mla157/hacs-obienergytracker-integration/commit/f9805fe36c93d5dceb4febf063de8cd01e2e82aa))
* Add Obi EnergyTracker integration with key improvements ([b6435e3](https://github.com/mla157/hacs-obienergytracker-integration/commit/b6435e30dfbe19a8c8f1d5f6821d5fe90b17dc0e))
* Add Obi EnergyTracker integration with key improvements ([99d1f87](https://github.com/mla157/hacs-obienergytracker-integration/commit/99d1f870c1e9d2a42ce598e1c73d3068ad9d37ee))
* Add release workflow and configuration for Obi Energy Tracker integration ([3bb64cb](https://github.com/mla157/hacs-obienergytracker-integration/commit/3bb64cb1a4d755ce7e0e1860a3efc56d32c44fc2))
* adds sensor data ([e47b0b3](https://github.com/mla157/hacs-obienergytracker-integration/commit/e47b0b340039bbca438df83a0eacc31dc1223365))
* **api:** Add JSON import for enhanced data handling ([fccb941](https://github.com/mla157/hacs-obienergytracker-integration/commit/fccb941f173201274d87b716cd3d047a931597cb))
* **api:** enhance device info retrieval and update bridge info method ([230f7fb](https://github.com/mla157/hacs-obienergytracker-integration/commit/230f7fbae9e262134f1cc70ea6ff0a5bc83d2bad))
* **api:** enhance device info retrieval and update bridge info method ([e181256](https://github.com/mla157/hacs-obienergytracker-integration/commit/e181256110add2df5218595d7ed37cbdccc21ff2))
* Enhance OBI Energy Tracker integration with new binary sensor and update platform ([48e44f7](https://github.com/mla157/hacs-obienergytracker-integration/commit/48e44f794ca78e32a468647eb5c5103284e0dbe4))
* Implement OAuth2 authentication for Obi Energy Tracker integration ([d4fb0cd](https://github.com/mla157/hacs-obienergytracker-integration/commit/d4fb0cdfe4ae413b9b982cca4f561933721aa720))
* Improve API bridge detection and configuration flow ([4f7af45](https://github.com/mla157/hacs-obienergytracker-integration/commit/4f7af45d27fe15c77e095de177ef09e7d8d552fe))
* **sensor:** add consumption forecast and standby power sensors ([7816cc8](https://github.com/mla157/hacs-obienergytracker-integration/commit/7816cc88992bf1b4ee578ee48a408ed23d2639ff))
* **sensor:** Add consumption forecast, standby power and puck diagnostic sensors ([#40](https://github.com/mla157/hacs-obienergytracker-integration/issues/40)) ([55edcc6](https://github.com/mla157/hacs-obienergytracker-integration/commit/55edcc642e80c6c7f262be7bb74f2f16293bf4f7))
* **sensor:** add feed-in meter reading sensor (Zählerstand Netzeinspeisung) ([8b8699c](https://github.com/mla157/hacs-obienergytracker-integration/commit/8b8699c5ec304469e1b4520514a76bdb525ca9bc))
* **sensor:** add firmware, hardware, OTA and upload interval sensors ([ccc2834](https://github.com/mla157/hacs-obienergytracker-integration/commit/ccc283463d7fb28fd1f3c9522f641f85f91e29b9))
* **sensor:** add new sensors for battery level, online status, connection strength, and last record received timestamp ([230f7fb](https://github.com/mla157/hacs-obienergytracker-integration/commit/230f7fbae9e262134f1cc70ea6ff0a5bc83d2bad))
* **sensor:** add new sensors for battery level, online status, connection strength, and last record received timestamp ([e181256](https://github.com/mla157/hacs-obienergytracker-integration/commit/e181256110add2df5218595d7ed37cbdccc21ff2))
* **sensor:** enhance ObiMeterReadingSensor to handle duplicate readings ([536f563](https://github.com/mla157/hacs-obienergytracker-integration/commit/536f5631fca9fdadd13b7a17c1355b5f8021abcd))


### Bug Fixes

* Correct condition checks for release creation in workflow ([67a66fd](https://github.com/mla157/hacs-obienergytracker-integration/commit/67a66fd48418097b1ff62772aca3e562de8d2a10))
* Correct version placement in manifest.json ([ad415ee](https://github.com/mla157/hacs-obienergytracker-integration/commit/ad415eedacb17090685013a8b3cfdd6e3540e581))
* Remove obsolete home_assistant version from manifest.json ([2795163](https://github.com/mla157/hacs-obienergytracker-integration/commit/27951634c6f3d96ac3a6d1ec43349609c24a6bef))
* resolve OAuth2 re-auth failures and apply integration-wide improvements ([0e6e5c5](https://github.com/mla157/hacs-obienergytracker-integration/commit/0e6e5c56d8001c3e93ebd818719be1d7c65ddb1b))
* Update documentation URL in manifest and remove obsolete manifest file ([04b3ec3](https://github.com/mla157/hacs-obienergytracker-integration/commit/04b3ec3f29b3bc3509837b84cd5f17836bb9cd54))
* Update image link for OBI Energy Tracker in README ([0ae63c8](https://github.com/mla157/hacs-obienergytracker-integration/commit/0ae63c8892846107ad5c26082bdeac505f725e5b))

## [0.6.0](https://github.com/mla157/hacs-obienergytracker-integration/compare/obi_energy_tracker-0.5.1...obi_energy_tracker-0.6.0) (2026-10-30)


### Features

* **api:** Add JSON import for enhanced data handling ([fccb941](https://github.com/mla157/hacs-obienergytracker-integration/commit/fccb941f173201274d87b716cd3d047a931597cb))

## [0.5.1](https://github.com/mla157/hacs-obienergytracker-integration/compare/obi_energy_tracker-0.5.0...obi_energy_tracker-0.5.1) (2026-10-30)


### Bug Fixes

* resolve OAuth2 re-auth failures and apply integration-wide improvements ([0e6e5c5](https://github.com/mla157/hacs-obienergytracker-integration/commit/0e6e5c56d8001c3e93ebd818719be1d7c65ddb1b))

## [0.5.0](https://github.com/mla157/hacs-obienergytracker-integration/compare/obi_energy_tracker-0.4.0...obi_energy_tracker-0.5.0) (2026-10-30)


### Features

* Improve API bridge detection and configuration flow ([4f7af45](https://github.com/mla157/hacs-obienergytracker-integration/commit/4f7af45d27fe15c77e095de177ef09e7d8d552fe))

## [0.4.0](https://github.com/mla157/hacs-obienergytracker-integration/compare/obi_energy_tracker-0.3.0...obi_energy_tracker-0.4.0) (2026-10-30)


### Features

* Improve API bridge detection and configuration flow ([4f7af45](https://github.com/mla157/hacs-obienergytracker-integration/commit/4f7af45d27fe15c77e095de177ef09e7d8d552fe))

## [0.6.0](https://github.com/mla157/hacs-obienergytracker-integration/compare/obi_energy_tracker-0.5.0...obi_energy_tracker-0.6.0) (2026-10-30)


### Features

* Add badges for Home Assistant Community Store and integration visibility ([f9805fe](https://github.com/mla157/hacs-obienergytracker-integration/commit/f9805fe36c93d5dceb4febf063de8cd01e2e82aa))
* Add Obi EnergyTracker integration with key improvements ([b6435e3](https://github.com/mla157/hacs-obienergytracker-integration/commit/b6435e30dfbe19a8c8f1d5f6821d5fe90b17dc0e))
* Add Obi EnergyTracker integration with key improvements ([99d1f87](https://github.com/mla157/hacs-obienergytracker-integration/commit/99d1f870c1e9d2a42ce598e1c73d3068ad9d37ee))
* Add release workflow and configuration for Obi Energy Tracker integration ([3bb64cb](https://github.com/mla157/hacs-obienergytracker-integration/commit/3bb64cb1a4d755ce7e0e1860a3efc56d32c44fc2))
* adds sensor data ([e47b0b3](https://github.com/mla157/hacs-obienergytracker-integration/commit/e47b0b340039bbca438df83a0eacc31dc1223365))
* **api:** enhance device info retrieval and update bridge info method ([230f7fb](https://github.com/mla157/hacs-obienergytracker-integration/commit/230f7fbae9e262134f1cc70ea6ff0a5bc83d2bad))
* **api:** enhance device info retrieval and update bridge info method ([e181256](https://github.com/mla157/hacs-obienergytracker-integration/commit/e181256110add2df5218595d7ed37cbdccc21ff2))
* Enhance OBI Energy Tracker integration with new binary sensor and update platform ([48e44f7](https://github.com/mla157/hacs-obienergytracker-integration/commit/48e44f794ca78e32a468647eb5c5103284e0dbe4))
* Implement OAuth2 authentication for Obi Energy Tracker integration ([d4fb0cd](https://github.com/mla157/hacs-obienergytracker-integration/commit/d4fb0cdfe4ae413b9b982cca4f561933721aa720))
* Improve API bridge detection and configuration flow ([4f7af45](https://github.com/mla157/hacs-obienergytracker-integration/commit/4f7af45d27fe15c77e095de177ef09e7d8d552fe))
* **sensor:** add consumption forecast and standby power sensors ([7816cc8](https://github.com/mla157/hacs-obienergytracker-integration/commit/7816cc88992bf1b4ee578ee48a408ed23d2639ff))
* **sensor:** Add consumption forecast, standby power and puck diagnostic sensors ([#40](https://github.com/mla157/hacs-obienergytracker-integration/issues/40)) ([55edcc6](https://github.com/mla157/hacs-obienergytracker-integration/commit/55edcc642e80c6c7f262be7bb74f2f16293bf4f7))
* **sensor:** add feed-in meter reading sensor (Zählerstand Netzeinspeisung) ([8b8699c](https://github.com/mla157/hacs-obienergytracker-integration/commit/8b8699c5ec304469e1b4520514a76bdb525ca9bc))
* **sensor:** add firmware, hardware, OTA and upload interval sensors ([ccc2834](https://github.com/mla157/hacs-obienergytracker-integration/commit/ccc283463d7fb28fd1f3c9522f641f85f91e29b9))
* **sensor:** add new sensors for battery level, online status, connection strength, and last record received timestamp ([230f7fb](https://github.com/mla157/hacs-obienergytracker-integration/commit/230f7fbae9e262134f1cc70ea6ff0a5bc83d2bad))
* **sensor:** add new sensors for battery level, online status, connection strength, and last record received timestamp ([e181256](https://github.com/mla157/hacs-obienergytracker-integration/commit/e181256110add2df5218595d7ed37cbdccc21ff2))
* **sensor:** enhance ObiMeterReadingSensor to handle duplicate readings ([536f563](https://github.com/mla157/hacs-obienergytracker-integration/commit/536f5631fca9fdadd13b7a17c1355b5f8021abcd))


### Bug Fixes

* Correct condition checks for release creation in workflow ([67a66fd](https://github.com/mla157/hacs-obienergytracker-integration/commit/67a66fd48418097b1ff62772aca3e562de8d2a10))
* Correct version placement in manifest.json ([ad415ee](https://github.com/mla157/hacs-obienergytracker-integration/commit/ad415eedacb17090685013a8b3cfdd6e3540e581))
* Remove obsolete home_assistant version from manifest.json ([2795163](https://github.com/mla157/hacs-obienergytracker-integration/commit/27951634c6f3d96ac3a6d1ec43349609c24a6bef))
* Update documentation URL in manifest and remove obsolete manifest file ([04b3ec3](https://github.com/mla157/hacs-obienergytracker-integration/commit/04b3ec3f29b3bc3509837b84cd5f17836bb9cd54))
* Update image link for OBI Energy Tracker in README ([0ae63c8](https://github.com/mla157/hacs-obienergytracker-integration/commit/0ae63c8892846107ad5c26082bdeac505f725e5b))

## [0.4.0](https://github.com/mla157/hacs-obienergytracker-integration/compare/obi_energy_tracker-0.3.0...obi_energy_tracker-0.4.0) (2026-10-25)


### Features

* **sensor:** Add consumption forecast, standby power and puck diagnostic sensors ([#40](https://github.com/mla157/hacs-obienergytracker-integration/issues/40)) ([55edcc6](https://github.com/mla157/hacs-obienergytracker-integration/commit/55edcc642e80c6c7f262be7bb74f2f16293bf4f7))

## [0.3.0](https://github.com/mla157/hacs-obienergytracker-integration/compare/obi_energy_tracker-0.2.0...obi_energy_tracker-0.3.0) (2026-10-25)


### Features

* Enhance OBI Energy Tracker integration with new binary sensor and update platform ([48e44f7](https://github.com/mla157/hacs-obienergytracker-integration/commit/48e44f794ca78e32a468647eb5c5103284e0dbe4))

## [0.2.0](https://github.com/mla157/hacs-obienergytracker-integration/compare/obi_energy_tracker-0.1.0...obi_energy_tracker-0.2.0) (2026-10-25)


### Features

* Add badges for Home Assistant Community Store and integration visibility ([f9805fe](https://github.com/mla157/hacs-obienergytracker-integration/commit/f9805fe36c93d5dceb4febf063de8cd01e2e82aa))
* Add Obi EnergyTracker integration with key improvements ([b6435e3](https://github.com/mla157/hacs-obienergytracker-integration/commit/b6435e30dfbe19a8c8f1d5f6821d5fe90b17dc0e))
* Add Obi EnergyTracker integration with key improvements ([99d1f87](https://github.com/mla157/hacs-obienergytracker-integration/commit/99d1f870c1e9d2a42ce598e1c73d3068ad9d37ee))
* Add release workflow and configuration for Obi Energy Tracker integration ([3bb64cb](https://github.com/mla157/hacs-obienergytracker-integration/commit/3bb64cb1a4d755ce7e0e1860a3efc56d32c44fc2))
* adds sensor data ([e47b0b3](https://github.com/mla157/hacs-obienergytracker-integration/commit/e47b0b340039bbca438df83a0eacc31dc1223365))
* **api:** enhance device info retrieval and update bridge info method ([230f7fb](https://github.com/mla157/hacs-obienergytracker-integration/commit/230f7fbae9e262134f1cc70ea6ff0a5bc83d2bad))
* **api:** enhance device info retrieval and update bridge info method ([e181256](https://github.com/mla157/hacs-obienergytracker-integration/commit/e181256110add2df5218595d7ed37cbdccc21ff2))
* Implement OAuth2 authentication for Obi Energy Tracker integration ([d4fb0cd](https://github.com/mla157/hacs-obienergytracker-integration/commit/d4fb0cdfe4ae413b9b982cca4f561933721aa720))
* **sensor:** add feed-in meter reading sensor (Zählerstand Netzeinspeisung) ([8b8699c](https://github.com/mla157/hacs-obienergytracker-integration/commit/8b8699c5ec304469e1b4520514a76bdb525ca9bc))
* **sensor:** add new sensors for battery level, online status, connection strength, and last record received timestamp ([230f7fb](https://github.com/mla157/hacs-obienergytracker-integration/commit/230f7fbae9e262134f1cc70ea6ff0a5bc83d2bad))
* **sensor:** add new sensors for battery level, online status, connection strength, and last record received timestamp ([e181256](https://github.com/mla157/hacs-obienergytracker-integration/commit/e181256110add2df5218595d7ed37cbdccc21ff2))
* **sensor:** enhance ObiMeterReadingSensor to handle duplicate readings ([536f563](https://github.com/mla157/hacs-obienergytracker-integration/commit/536f5631fca9fdadd13b7a17c1355b5f8021abcd))


### Bug Fixes

* Correct version placement in manifest.json ([ad415ee](https://github.com/mla157/hacs-obienergytracker-integration/commit/ad415eedacb17090685013a8b3cfdd6e3540e581))
* Remove obsolete home_assistant version from manifest.json ([2795163](https://github.com/mla157/hacs-obienergytracker-integration/commit/27951634c6f3d96ac3a6d1ec43349609c24a6bef))
* Update documentation URL in manifest and remove obsolete manifest file ([04b3ec3](https://github.com/mla157/hacs-obienergytracker-integration/commit/04b3ec3f29b3bc3509837b84cd5f17836bb9cd54))
* Update image link for OBI Energy Tracker in README ([0ae63c8](https://github.com/mla157/hacs-obienergytracker-integration/commit/0ae63c8892846107ad5c26082bdeac505f725e5b))
