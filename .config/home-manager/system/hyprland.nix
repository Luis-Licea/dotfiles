{ pkgs, ... }: {
  imports = [
    ./beets.nix
  ];
  programs = {
    geary.enable = true;
    hyprland = {
      enable = true;
      withUWSM = false;
    };
    hyprlock.enable = true;
  };
  services.hypridle.enable = true;

  environment = {
    systemPackages = with pkgs; [
      adwaita-icon-theme # Fix missing icons.
      baobab # disk usage analyzer
      bluetuith # Control bluetooth via waybar
      dunst # Notification server.
      gnome-calendar
      gnome-clocks
      gnome-disk-utility
      gnome-system-monitor
      hyprshot # Screenshot utility.
      libnotify # Notification commands.
      pwvucontrol # Volume control.
      waybar
      wlogout # Logout menu.
      wofi
      xdg-utils # for opening default programs when clicking links
      thunar # dolphin installs the fucking annoying, intrusive kwallet

      # Screenshots
      grim
      slurp
      tesseract
      wl-clipboard

      # Terminal
      kitty

      # Music
      eartag
      parabolic

      lollypop # Music player
      lrcget # Synced lyrics downloader

      # Version control
      git
      git-lfs
      gitui

      # Browsers
      brave # Essential.
      ungoogled-chromium # Used for isolation.

      # Nixos
      cached-nix-shell
      home-manager

      mpv # HM version does not work correctly.
      obs-studio
      paperwork # HM version is a few minor versions behind.
      simple-scan # HM version does not work correctly.

      tealdeer # Man pages

      fd # Friendly 'find' alternative

      # Search
      fzf # Fuzzy finder.
      ripgrep # Search files.

      keepassxc

      # Files
      onlyoffice-desktopeditors

      # Finance
      actual-server
    ];
    etc."greetd/environments".text = ''
      Hyprland
    '';
  };

  services.greetd = rec {
    enable = true;
    settings = {
      # Automatic login.
      initial_session = {
        command = "start-hyprland";
        user = "luis";
      };
      default_session = settings.initial_session;
    };
  };
}
