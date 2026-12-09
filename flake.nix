{
  description = "A widget framework for building desktop shells, written and configurable in Python";

  inputs = {
    nixpkgs.url = "github:NixOS/nixpkgs/nixos-unstable";

    ignis-gvc = {
      url = "github:ignis-sh/ignis-gvc";
      inputs.nixpkgs.follows = "nixpkgs";
    };

    rust-overlay = {
      url = "github:oxalica/rust-overlay";
      inputs.nixpkgs.follows = "nixpkgs";
    };

    crane.url = "github:ipetkov/crane";
  };

  outputs = {
    self,
    nixpkgs,
    ignis-gvc,
    rust-overlay,
    crane,
    ...
  }: let
    systems = ["x86_64-linux" "aarch64-linux"];
    forAllSystems = nixpkgs.lib.genAttrs systems;
    version = import ./nix/version.nix {inherit self;};

    overlays = [
      rust-overlay.overlays.default
    ];
  in {
    packages = forAllSystems (system: let
      pkgs = import nixpkgs {
        inherit system overlays;
      };

      inherit (pkgs) lib;

      customRustToolchain = pkgs.rust-bin.nightly.latest.default;

      craneLib =
        (crane.mkLib pkgs).overrideToolchain customRustToolchain;

      src = craneLib.cleanCargoSource ./.;

      commonArgs = {
        inherit src;
        strictDeps = true;

        buildInputs = with pkgs; [
          glib
          gdk-pixbuf
        ];

        nativeBuildInputs = with pkgs; [
          pkg-config
          python313
        ];

        # doCheck = false;
      };

      cargoArtifacts = craneLib.buildDepsOnly commonArgs;

      individualCrateArgs =
        commonArgs
        // {
          inherit cargoArtifacts;
          doCheck = false;
        };

      fileSetForCrate = crates:
        lib.fileset.toSource {
          root = ./.;
          fileset = lib.fileset.unions ([
              ./Cargo.toml
              ./Cargo.lock
              (craneLib.fileset.commonCargoSources ./crates/ignis-core)
              (craneLib.fileset.commonCargoSources ./crates/ignis-core-proc)
              (craneLib.fileset.commonCargoSources ./crates/py-ignis-core)
              (craneLib.fileset.commonCargoSources ./crates/py-ignis-core-proc)
            ]
            ++ map (crate: craneLib.fileset.commonCargoSources crate) crates);
        };

      _mkWheelPkg = {
        pname,
        version,
        crate_name,
        crates,
      }:
        craneLib.buildPackage (
          individualCrateArgs
          // {
            pname = "${pname}-wheel";
            inherit version;
            src = fileSetForCrate crates;

            nativeBuildInputs = commonArgs.nativeBuildInputs ++ [pkgs.maturin];

            # Use crane's hooks instead of overriding whole phases, so that
            # cargoArtifacts, vendored deps and pre/post hooks still apply.
            buildPhaseCargoCommand = ''
              maturin build --offline --release --target-dir target --manifest-path crates/${crate_name}/Cargo.toml
            '';

            # maturin writes no cargo build log for crane to install from.
            doNotPostBuildInstallCargoBinaries = true;

            installPhaseCommand = ''
              mkdir -p $out
              cp target/wheels/*.whl $out/
            '';
          }
        );

      mkPythonPkg = {
        pname,
        version,
        crate_name,
        crates,
        dependencies ? [],
      }:
        pkgs.python313Packages.buildPythonPackage {
          inherit pname version dependencies;
          format = "wheel";
          src = _mkWheelPkg {inherit pname version crate_name crates;};
          doCheck = false;

          unpackPhase = ''
            runHook preUnpack

            wheel=$(find "$src" -maxdepth 1 -name '*.whl' -print -quit)
            if [ -z "$wheel" ]; then
              echo "error: no wheel found in $src"
              exit 1
            fi

            mkdir -p dist
            cp -r "$wheel" "dist/$(stripHash "$wheel")"
          '';
        };

      # Pure-Python package (setuptools), not a maturin wheel.
      ignis-core = pkgs.callPackage ./crates/py-ignis-core {
        pythonPackages = pkgs.python313Packages;
      };
    in {
      ignis = pkgs.callPackage ./nix {
        inherit version;
        ignis-gvc = ignis-gvc.packages.${system}.ignis-gvc;
      };

      default = self.packages.${system}.ignis;

      inherit ignis-core;

      ignis-applications = mkPythonPkg {
        pname = "ignis-applications";
        crate_name = "py_applications";
        version = "0.1.0";
        crates = [./crates/ignis_events ./crates/applications ./crates/py_applications];
      };

      ignis-notifications = mkPythonPkg {
        pname = "ignis-notifications";
        crate_name = "py_notifications";
        version = "0.1.0";
        crates = [./crates/ignis_events ./crates/notifications ./crates/py_notifications];
      };

      ignis-mpris = mkPythonPkg {
        pname = "ignis-mpris";
        crate_name = "py-mpris";
        version = "0.1.0";
        crates = [./crates/mpris ./crates/py-mpris];
        dependencies = [ignis-core];
      };
    });

    formatter = forAllSystems (system: nixpkgs.legacyPackages.${system}.alejandra);

    devShells = forAllSystems (system:
      import ./nix/devshell.nix {
        inherit self;
        pkgs = import nixpkgs {
          inherit system overlays;
        };
        ignis-gvc = ignis-gvc.packages.${system}.ignis-gvc;
      });

    overlays.default = final: prev: {inherit (self.packages.${prev.system}) ignis;};

    homeManagerModules = {
      ignis = import ./nix/hm-module.nix {inherit self ignis-gvc;};
      default = self.homeManagerModules.ignis;
    };
  };
}
