{ pkgs ? import <nixpkgs> { } }:

pkgs.python3Packages.buildPythonApplication {
  pname = "time-for-gold-bible";
  version = "1.4.0";
  format = "other";
  src = ./.;

  nativeBuildInputs = [
    (pkgs.wrapGAppsHook3 or pkgs.wrapGAppsHook)
    pkgs.gobject-introspection
  ];
  buildInputs = [
    pkgs.gtk3 pkgs.at-spi2-core pkgs.gsettings-desktop-schemas
    pkgs.gst_all_1.gstreamer pkgs.gst_all_1.gst-plugins-base pkgs.gst_all_1.gst-plugins-good
  ];
  propagatedBuildInputs = [ pkgs.python3Packages.pygobject3 ];

  dontWrapGApps = true;
  installPhase = ''
    install -Dm644 app_voices.py $out/${pkgs.python3.sitePackages}/app_voices.py
    install -Dm755 time_for_gold_bible.py $out/bin/time-for-gold-bible
    install -Dm644 lamp_data.py $out/share/time-for-gold-bible/lamp_data.py
    install -Dm644 -t $out/share/time-for-gold-bible/data data/*.gz
    install -Dm644 time-for-gold-bible.desktop $out/share/applications/time-for-gold-bible.desktop
  '';
  preFixup = ''
    makeWrapperArgs+=("''${gappsWrapperArgs[@]}" --prefix PATH : ${pkgs.lib.makeBinPath [ pkgs.espeak-ng pkgs.procps ]})
  '';

  meta = {
    description = "The whole Bible, devotionals, a Bible dictionary and Bible games, for blind and sighted people";
    license = pkgs.lib.licenses.agpl3Plus;
    mainProgram = "time-for-gold-bible";
  };
}
