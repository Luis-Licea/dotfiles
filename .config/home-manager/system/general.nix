{
  pkgs,
  config,
  lib,
  ...
}:
{
  imports = [
    # ./8bitdo.nix
    # ./dwl.nix
    # ./gnome.nix
    ./synology.nix
    ./ai.nix
    ./game.nix
    ./hyprland.nix
    ./shell.nix
    ./pager.nix
    ./yazi.nix
    ./helix.nix
    ./fonts.nix
    ./printer.nix
    # ./wine.nix
    # ./audio.nix
    # ./block-youtube.nix
    ./ntfs.nix
    # ./virtualization.nix
  ];

  nix = {
    settings = {
      experimental-features = [
        "nix-command"
        "flakes"
      ];
      use-xdg-base-directories = true;
    };
    # package = pkgs.nixVersions.nix_2_19;
  };

  # Configure the /tmp folder.
  boot.tmp = {
    # Make NixOS put /tmp on a tmpfs.
    useTmpfs = true;
    # The maximum amount of RAM /tmp is allowed to take.
    tmpfsSize = "%80";
  };

  boot.loader.systemd-boot.configurationLimit = 8;

  # Might need to `rfkill unblock bluetooth`.
  hardware = {
    # Enable proprietary blobs to avoid choppy Bluetooth.
    enableAllFirmware = true;
    bluetooth = {
      enable = true;
      # Enable support for the PS3 DualShock 3.
      input.General = {
        ClassicBondedOnly = false;
      };
    };
  };

  environment = {
    # Equivalent to `/etc/profile`.
    sessionVariables = rec {
      XDG_BIN_HOME = "$HOME/.local/bin"; # Not officially in the specification
      XDG_CACHE_HOME = "$HOME/.cache";
      XDG_CONFIG_HOME = "$HOME/.config";
      XDG_DATA_HOME = "$HOME/.local/share";
      XDG_DESKTOP_DIR = "$HOME/Desktop";
      XDG_DOCUMENTS_DIR = "$HOME/Documents";
      XDG_DOWNLOAD_DIR = "$HOME/Downloads";
      XDG_MUSIC_DIR = "$HOME/Music";
      XDG_PICTURES_DIR = "$HOME/Pictures";
      XDG_PROJECTS_DIR = "$HOME/Projects";
      XDG_PUBLICSHARE_DIR = "$HOME/Public";
      XDG_STATE_HOME = "$HOME/.local/state";
      XDG_TEMPLATES_DIR = "$HOME/Templates";
      XDG_VIDEOS_DIR = "$HOME/Videos";
      PATH = [
        "${XDG_BIN_HOME}"
        "${XDG_BIN_HOME}/scripts"
      ];

      # XDG-Ninja
      CARGO_HOME = "${XDG_DATA_HOME}/cargo"; # [cargo]: $HOME/.cargc
      GNUPGHOME = "${XDG_DATA_HOME}/gnupg"; # [gnupg]: $HOME/.gnupe
      KERAS_HOME = "${XDG_STATE_HOME}/keras"; # [python-tensorflow]: $HOME/.kerag
      NODE_REPL_HISTORY = "${XDG_DATA_HOME}/node_repl_history"; # [nodejs]: $HOME/.node_repl_historm
      PASSWORD_STORE_DIR = "${XDG_DATA_HOME}/pass"; # [pass]: $HOME/.password-storo
      PYTHONSTARTUP = "$HOME/python/pythonrc"; # [python]: $HOME/.python_historp
      RUSTUP_HOME = "${XDG_DATA_HOME}/rustup"; # [rustup]: $HOME/.rustus
      W3M_DIR = "${XDG_CONFIG_HOME}/w3m"; # [w3m]: $HOME/.w3y
      ZDOTDIR = "${XDG_CONFIG_HOME}/zsh"; # [zsh]: $HOME.zshry
    };

    # Equivalent to `/etc/environment`.
    variables = {
      # Change log file path.
      NVIM_LOG_FILE = "/tmp/nvim/log";

      # Disallow shell commands in less.
      LESSSECURE = "1";
    };
  };

  # Enable the OpenSSH daemon.
  services.openssh.enable = true;

  # Disable annoying prompt to enter credentials when opening Thunar or Brave.
  services.gnome.gnome-keyring.enable = lib.mkForce false;

  system = {
    # Automate updating nixos channel.
    autoUpgrade = {
      enable = true;
      persistent = true; # Catches up on missed upgrades if the system was off
      dates = "17:00"; # Schedule time (systemd time format)
      randomizedDelaySec = "45min"; # Prevents server overload
      allowReboot = false; # Set to true if automatic reboots are desired
    };

    # Copy the NixOS configuration file and link it from the resulting system
    # (/run/current-system/configuration.nix). This is useful in case you
    # accidentally delete configuration.nix.
    copySystemConfiguration = false;
  };

  # Whether to generate the manual page index caches. This allows searching for
  # a page or keyword using utilities like apropos(1) and the -k option of
  # man(1).
  documentation.man.cache.enable = true;
}
