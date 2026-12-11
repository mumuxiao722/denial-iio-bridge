# denial-iio-bridge

Temporary D-Bus shim that lets [Denial](https://github.com/denialwm/denial)
auto-rotate on systems that use `iio-sensor-proxy` instead of Phonewave's
`steinerd`.

Denial reads orientation, ambient light and proximity from
`org.steinerd.Sensors1`. Phonewave ships that service; most distributions do
not. This daemon exposes the same interface backed by
`net.hadess.SensorProxy`, so Denial gets rotation, automatic brightness and
call proximity without a Phonewave or fastrpc build.

It is a stopgap and will be removed once Denial supports `iio-sensor-proxy`
natively: [denialwm/denial#391](https://github.com/denialwm/denial/issues/391).

## Mapping

| `org.steinerd.Sensors1` | `net.hadess.SensorProxy` |
| --- | --- |
| `Claim("orientation")` / `Release("orientation")` | `ClaimAccelerometer` / `ReleaseAccelerometer` |
| `HasOrientation`, `Orientation` | `HasAccelerometer`, `AccelerometerOrientation` |
| `Claim("light")` / `Release("light")` | `ClaimLight` / `ReleaseLight` |
| `HasLight`, `Light` | `HasAmbientLight`, `LightLevel` |
| `Claim("proximity")` / `Release("proximity")` | `ClaimProximity` / `ReleaseProximity` |
| `HasProximity`, `Near` | `HasProximity`, `ProximityNear` |

The orientation strings are identical on both sides (`normal`, `left-up`,
`right-up`, `bottom-up`), so no translation is needed. `PropertiesChanged` is
forwarded only for sensors that are currently claimed.

## Requirements

- Python 3 with PyGObject (`python3-gobject-base` on Fedora, `python3-gi` on
  Debian)
- `iio-sensor-proxy` with a working accelerometer (for Fedora on sheng, the
  pocketblue build, so SSC sensors work)

## Install

Fedora:

```bash
sudo dnf install ./denial-iio-bridge-*.noarch.rpm
```

Debian/Ubuntu:

```bash
sudo apt install ./denial-iio-bridge_*.deb
```

The packages install and enable the service and add the D-Bus policy. Reboot
(or restart `dbus-broker` / `dbus` and log out and back in) so the policy is
loaded and Denial reconnects to the new service.

### From source

```bash
sudo install -Dm755 denial-iio-bridge /usr/libexec/denial-iio-bridge
sudo install -Dm644 systemd/denial-iio-bridge.service /usr/lib/systemd/system/
sudo install -Dm644 dbus/org.steinerd.conf /usr/share/dbus-1/system.d/
sudo systemctl daemon-reload
sudo systemctl restart dbus-broker   # or dbus on Debian
sudo systemctl enable --now denial-iio-bridge
```

## Remove

Fedora:

```bash
sudo dnf remove denial-iio-bridge
```

Debian/Ubuntu:

```bash
sudo apt remove denial-iio-bridge
```

Reboot (or restart `dbus-broker` / `dbus`) so the D-Bus policy is dropped.

### From source

```bash
sudo systemctl disable --now denial-iio-bridge
sudo rm /usr/lib/systemd/system/denial-iio-bridge.service \
        /usr/libexec/denial-iio-bridge \
        /usr/share/dbus-1/system.d/org.steinerd.conf
sudo systemctl daemon-reload
sudo systemctl restart dbus-broker
```

## Verify

```bash
busctl --system introspect org.steinerd /org/steinerd
sudo journalctl -b | grep -E "steinerd bridge ready|claimed a system sensor"
```

A working session logs:

```
denial-iio-bridge: org.steinerd bridge ready
denial-iio-bridge: claimed orientation
deniald: INFO deniald::system_sensor: claimed a system sensor sensor="orientation"
```

## Remove

```bash
sudo systemctl disable --now denial-iio-bridge
sudo rm /usr/lib/systemd/system/denial-iio-bridge.service \
        /usr/libexec/denial-iio-bridge \
        /usr/share/dbus-1/system.d/org.steinerd.conf
sudo systemctl daemon-reload
sudo systemctl restart dbus-broker
```

## Tested on

Fedora 45, Xiaomi Pad 6S Pro (sm8550, DSI-1), Denial 0.7.0 with
`DENIAL_NO_VULKAN=1`. Rotation follows the tablet; light and proximity are
mapped but only exercised when Denial claims them.
