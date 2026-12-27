// SPDX-License-Identifier: Apache-2.0
// SPDX-FileCopyrightText: 2026 Sehan64

// Only C code compiled against public API 30 headers belongs in the launcher.
use std::path::PathBuf;
use std::process::Command;

fn main() {
    let out = PathBuf::from(std::env::var_os("OUT_DIR").unwrap());
    let mut sources = vec!["resolver/fps_resolve.c", "src/native.c"];
    if std::env::var_os("CARGO_FEATURE_GRAPHICS").is_some() {
        sources.extend([
            "src/backend.c",
            "src/attest.c",
            "probes/loader/bundle.c",
            "third_party/xz-sha256/sha256.c",
        ]);
        for header in [
            "src/registry.h",
            "src/attest.h",
            "shim/fps_backend.h",
            "shim/fps_shim.h",
            "probes/loader/bundle.h",
            "third_party/xz-sha256/check.h",
        ] {
            println!("cargo:rerun-if-changed={header}");
        }
    }
    println!("cargo:rerun-if-env-changed=FPS_NDK_TOOLCHAIN");
    println!("cargo:rerun-if-changed=scripts/cc-ndk.sh");
    for source in sources {
        let obj = out
            .join(PathBuf::from(source).file_stem().unwrap())
            .with_extension("o");
        let status = Command::new("scripts/cc-ndk.sh")
            .args([
                "-O2",
                "-Wall",
                "-Wextra",
                "-Werror",
                "-DFPS_NO_MAIN",
                "-DFPS_PACKAGE_V2",
                "-Isrc",
                "-fvisibility=hidden",
                "-Ishim",
                "-Iprobes/loader",
                "-Ithird_party/xz-sha256",
                "-c",
                source,
                "-o",
            ])
            .arg(&obj)
            .status()
            .expect("run NDK clang");
        assert!(status.success(), "compile failed: {source}");
        println!("cargo:rerun-if-changed={source}");
        println!("cargo:rustc-link-arg={}", obj.display());
    }
    println!("cargo:rustc-link-arg=-Wl,-z,max-page-size=16384,-z,now");
    println!("cargo:rustc-link-lib=dylib=dl");
    println!("cargo:rustc-link-lib=dylib=binder_ndk");
}
