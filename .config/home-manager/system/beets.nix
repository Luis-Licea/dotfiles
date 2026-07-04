{
  pkgs,
  lib,
  ...
}:
let
  beetsXtractor = pkgs.python3Packages.buildPythonPackage rec {
    pname = "beets-xtractor";
    version = "0.4.2";
    pyproject = true;
    src = pkgs.fetchFromGitHub {
      owner = "adamjakab";
      repo = "BeetsPluginXtractor";
      rev = "v${version}";
      hash = "sha256-it4qQ2OS4qBEaGLJK8FVGpjlvg0MQICazV7TAM8lH9s=";
    };
    build-system = [ pkgs.python3Packages.setuptools ];
    dependencies = [ pkgs.python3Packages.pyyaml ];
    pythonRelaxDeps = [ "beets" ];
    dontCheckRuntimeDeps = true;
    # Tests expect a beets runtime/library fixture and external extractor assets.
    doCheck = false;
    meta = {
      description = "Beets plugin for extracting acoustic metadata with Essentia";
      homepage = "https://github.com/adamjakab/BeetsPluginXtractor";
      license = lib.licenses.mit;
    };
  };
  gaia = pkgs.callPackage ./gaia.nix { };
  essentiaExtractor = pkgs.callPackage ./essentia/default.nix { inherit gaia; };
in
{
  environment.systemPackages = [
    essentiaExtractor
    gaia
    # pkgs.essentia-extractor
    (pkgs.python3.withPackages (python-pkgs: [
      python-pkgs.beets
      beetsXtractor
    ]))
  ];
}
