Name:           denial-iio-bridge
Version:        0.1.0
Release:        1%{?dist}
Summary:        org.steinerd shim backed by iio-sensor-proxy for Denial

License:        GPL-3.0-or-later
URL:            https://github.com/mumuxiao722/denial-iio-bridge
Source0:        %{url}/archive/refs/tags/v%{version}.tar.gz#/%{name}-%{version}.tar.gz

%{!?_unitdir:%global _unitdir %{_prefix}/lib/systemd/system}

BuildArch:      noarch
Requires:       python3-gobject-base
Requires:       iio-sensor-proxy

%description
Denial reads orientation, ambient light and proximity from Phonewave's
steinerd (org.steinerd.Sensors1).  This service exposes the same D-Bus
interface backed by net.hadess.SensorProxy (iio-sensor-proxy), so Denial
auto-rotation, automatic brightness and call proximity work on distributions
that do not package Phonewave.

A stopgap until denialwm/denial#391 is resolved.

%prep
%autosetup

%build

%install
install -Dm755 denial-iio-bridge %{buildroot}%{_libexecdir}/denial-iio-bridge
install -Dm644 systemd/denial-iio-bridge.service \
    %{buildroot}%{_unitdir}/denial-iio-bridge.service
install -Dm644 dbus/org.steinerd.conf \
    %{buildroot}%{_datadir}/dbus-1/system.d/org.steinerd.conf

%files
%license LICENSE
%doc README.md
%{_libexecdir}/denial-iio-bridge
%{_unitdir}/denial-iio-bridge.service
%{_datadir}/dbus-1/system.d/org.steinerd.conf

%post
systemctl daemon-reload >/dev/null 2>&1 || :
systemctl enable denial-iio-bridge.service >/dev/null 2>&1 || :

%preun
if [ $1 -eq 0 ]; then
    systemctl disable --now denial-iio-bridge.service >/dev/null 2>&1 || :
fi

%postun
systemctl daemon-reload >/dev/null 2>&1 || :

%changelog
* Fri Dec 11 2026 mumuxiao722 <zy349931@163.com> - 0.1.0-1
- Initial package
