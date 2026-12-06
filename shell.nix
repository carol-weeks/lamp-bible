{ pkgs ? import <nixpkgs> { } }:
pkgs.mkShell {
  packages = [
    (pkgs.python3.withPackages (p: [ p.pygobject3 ]))
    pkgs.gtk3 pkgs.gobject-introspection pkgs.at-spi2-core pkgs.espeak-ng
    pkgs.gst_all_1.gstreamer pkgs.gst_all_1.gst-plugins-base pkgs.gst_all_1.gst-plugins-good
  ];
}
