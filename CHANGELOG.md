# Changelog

All notable changes to this project. The version is the one in
`components/vanmoof_ble/__init__.py` (`COMPONENT_VERSION`). When a new version
reaches `main`, a GitHub Action creates the tag `vX.Y.Z` and a release whose notes
are the matching section below.

## [1.11.1] - 2026-12-18

### Fixed

- Builds again with ESPHome 2026.12 and newer. ESPHome now uses ESP-IDF 6, which
  ships mbedTLS 4; mbedTLS 4 no longer provides `mbedtls/aes.h`, so the
  `vanmoof_ble` component stopped compiling. The bike encryption now uses
  ESP-IDF's own AES driver (`esp_aes`), which works with ESP-IDF 5 and 6 and uses
  the ESP32's hardware AES block. Behaviour and configuration are unchanged.

### Update

Change `ref:` and the `external_components` source to `v1.11.1` (see README) and
install the firmware again.

## [1.11.0] - 2026-11-26

First public release: `vanmoof_ble` ESPHome component, one package per bike
(`vanmoof/bike.yaml`), Home Assistant charging blueprint and dashboard card.
See the [v1.11.0 release](https://github.com/strehlma/esphome-moof-monitor/releases/tag/v1.11.0).
