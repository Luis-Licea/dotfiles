{ pkgs, lib, ... }: {
  home.packages = with pkgs; [
    neovim # Needed by vscode-neovim plugin.
  ];
  nixpkgs.config.allowUnfreePredicate =
    pkg: builtins.elem (lib.getName pkg) [ "vscode-extension-mhutchie-git-graph" ];
  programs.vscodium = {
    enable = true;
    # package = pkgs.vscodium;
    profiles.default.extensions = with pkgs.vscode-extensions; [
      # alefragnani.project-manager
      asvetliakov.vscode-neovim
      charliermarsh.ruff
      christian-kohler.path-intellisense
      continue.continue
      dbaeumer.vscode-eslint
      eamodio.gitlens
      esbenp.prettier-vscode
      kamadorueda.alejandra
      mhutchie.git-graph
      # ms-python.debugpy
      ms-python.python
      myriad-dreamin.tinymist
      redhat.vscode-yaml
      # rvest.vs-code-prettier-eslint
      streetsidesoftware.code-spell-checker
      # streetsidesoftware.code-spell-checker-spanish
      # surv.typst-math
      tamasfe.even-better-toml
      thenuprojectcontributors.vscode-nushell-lang
      timonwong.shellcheck
      tomoki1207.pdf
    ];
    # ++ pkgs.vscode-utils.extensionsFromVscodeMarketplace [
    #   {
    #     name = "privy-vscode";
    #     publisher = "Privy";
    #     version = "0.2.8";
    #     sha256 = "sha256-T5qveWZj/6H5iE73QLVCPIMeBTNl0GEGcTHyY+jRrmQ=";
    #   }
    # ];
  };
}
