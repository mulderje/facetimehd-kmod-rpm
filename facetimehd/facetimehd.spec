%if 0%{?fedora}
%global debug_package %{nil}
%endif

%global srcname facetimehd

%global forgeurl https://github.com/patjak/%{srcname}
%global tag 0.7.2
%forgemeta

Name:       facetimehd
Version:    %{tag}
Release:    2%{?dist}
Summary:    Kernel module for FacetimeHD webcam
License:    GPL-2.0-only
URL:        %{forgeurl}
Source:     %{forgesource}

BuildArch:  noarch
ExclusiveArch:  x86_64

Provides: %{name}-kmod-common = %{version}
Requires: %{name}-kmod >= %{version}

Requires: %{name}-firmware

%description
Linux driver for the Facetime HD (Broadcom 1570) PCIe webcam found in recent
Macbooks.

%prep
%forgeautosetup

%install
install -d -m 0755 %{buildroot}%{_sysconfdir}/modules-load.d
install -p -m 0644 /dev/stdin %{buildroot}%{_sysconfdir}/modules-load.d/facetimehd.conf <<'EOF'
# Load facetimehd.ko at boot
facetimehd
EOF

# modprobe.d content comes from upstream's dkms.conf (MODULES_CONF entries, currently
# "blacklist bdc_pci"), so it follows upstream; the build fails if none are found.
install -d -m 0755 %{buildroot}%{_sysconfdir}/modprobe.d
{
    echo "# From upstream dkms.conf (MODULES_CONF)"
    sed -n 's/^MODULES_CONF\[[0-9]*\]="\(.*\)"$/\1/p' dkms.conf
} > %{buildroot}%{_sysconfdir}/modprobe.d/facetimehd.conf
grep -q '^[^#]' %{buildroot}%{_sysconfdir}/modprobe.d/facetimehd.conf
chmod 0644 %{buildroot}%{_sysconfdir}/modprobe.d/facetimehd.conf

# modules-load.d above makes dracut put the driver in the initramfs, which gets
# firmware.bin (MODULE_FIRMWARE) but not the sensor calibration file. Leave the
# driver out so it loads from the root filesystem, where both files are.
install -d -m 0755 %{buildroot}%{_prefix}/lib/dracut/dracut.conf.d
install -p -m 0644 /dev/stdin %{buildroot}%{_prefix}/lib/dracut/dracut.conf.d/90-facetimehd.conf <<'EOF'
omit_drivers+=" facetimehd "
EOF

%files
%license LICENSE
%doc README.md
%config(noreplace) %{_sysconfdir}/modules-load.d/facetimehd.conf
%config(noreplace) %{_sysconfdir}/modprobe.d/facetimehd.conf
%{_prefix}/lib/dracut/dracut.conf.d/90-facetimehd.conf

%changelog
* Mon Dec 14 2026 Milkmansson <2778673+milkmansson@users.noreply.github.com> - 0.7.2-2
- Keep the driver out of the initramfs so the sensor calibration file loads

* Sun Oct 25 2026 github-actions <noreply@github.com> - 0.7.2-1
- Update to 0.7.2 release

* Sun Oct 25 2026 Jon Mulder <jon.e.mulder@gmail.com> - 0.7.0.1-1
- Restrict to x86_64 (driver and firmware are x86 only; no i686 kernels in Fedora)
- Ship modprobe.d/facetimehd.conf generated from upstream dkms.conf (blacklist bdc_pci)

* Sun Apr 19 2026 Jon Mulder <jon.e.mulder@gmail.com> - 0.7.0.1-1
- Update to 0.7.0.1 release (fixes build against kernel >= 7.0)
- Package upstream LICENSE and README.md via %%license/%%doc macros
- Mark package noarch; drop deprecated Group tag and legacy %%clean cruft
- Drop unused DKMS source tree under /usr/src

* Mon Mar 17 2025 Jon Mulder <jon.e.mulder@gmail.com>
- Update to 0.6.13 release

* Tue Mar 19 2024 Jon Mulder <jon.e.mulder@gmail.com>
- Updated upstream build and spec file to build
