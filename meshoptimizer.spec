%define libname %mklibname meshoptimizer
%define devname %mklibname -d meshoptimizer

Summary:	Mesh optimization library for GPU rendering
Name:		meshoptimizer
Version:	1.2
Release:	1
Group:		System/Libraries
License:	MIT
URL:		https://meshoptimizer.org/
Source0:	https://github.com/zeux/meshoptimizer/archive/v%{version}/%{name}-%{version}.tar.gz

BuildSystem:	cmake
BuildOption:	-DMESHOPT_BUILD_SHARED_LIBS:BOOL=ON
BuildOption:	-DMESHOPT_BUILD_DEMO:BOOL=ON
BuildOption:	-DMESHOPT_SOVERSION=1

%description
meshoptimizer makes triangle meshes smaller and faster to render. Algorithms
cover vertex-cache and overdraw optimization, simplification, clusterization
and index/vertex compression. Blender uses it for glTF meshopt compression.

%package -n %{libname}
Summary:	Shared library for %{name}
Group:		System/Libraries

%description -n %{libname}
The shared meshoptimizer library.

%package -n %{devname}
Summary:	Development files for %{name}
Group:		Development/C++
Requires:	%{libname} = %{EVRD}
Provides:	%{name}-devel = %{EVRD}

%description -n %{devname}
Headers and CMake config files for developing applications that use
meshoptimizer.

%pgo
# Train on a generated sphere (vertex cache, overdraw, simplify, encode).
python - <<'PY'
import math
from pathlib import Path
rings, segs = 48, 96
verts = []
for i in range(rings + 1):
    v = i / rings
    phi = math.pi * v
    for j in range(segs):
        u = j / segs
        th = 2 * math.pi * u
        verts.append((math.sin(phi) * math.cos(th), math.cos(phi), math.sin(phi) * math.sin(th)))
faces = []
for i in range(rings):
    for j in range(segs):
        a = i * segs + j
        b = a + segs
        nj = (j + 1) % segs
        faces.append((a + 1, i * segs + nj + 1, b + 1))
        faces.append((b + 1, i * segs + nj + 1, b + nj - j + 1))
p = Path("pgo-sphere.obj")
with p.open("w") as f:
    for x, y, z in verts:
        f.write(f"v {x:.6f} {y:.6f} {z:.6f}\n")
    for a, b, c in faces:
        f.write(f"f {a} {b} {c}\n")
print(f"wrote {p} verts={len(verts)} faces={len(faces)}")
PY
_b=_OMV_rpm_build
export LD_LIBRARY_PATH="$PWD/$_b${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
demo=$(find "$_b" -type f -name meshoptdemo -perm -111 | head -1)
"$demo" pgo-sphere.obj
"$demo" -n pgo-sphere.obj

%files -n %{libname}
%license LICENSE.md
%doc README.md
%{_libdir}/libmeshoptimizer.so.*

%files -n %{devname}
%{_includedir}/meshoptimizer.h
%{_libdir}/libmeshoptimizer.so
%{_libdir}/cmake/meshoptimizer/
