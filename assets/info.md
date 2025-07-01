# LightCHAT Assets

This directory contains application assets including icons, images, and other resources.

## Files

- `icon.icns` - macOS application icon (high resolution)
- `icon.ico` - Windows application icon
- `icon.png` - Cross-platform PNG icon
- `logo.png` - Application logo for branding
- `splash.png` - Splash screen image (if used)

## Icon Specifications

### macOS (ICNS)
- Format: ICNS container with multiple resolutions
- Sizes: 16x16, 32x32, 64x64, 128x128, 256x256, 512x512, 1024x1024
- Color: Full color with transparency

### Windows (ICO)
- Format: ICO container with multiple resolutions  
- Sizes: 16x16, 32x32, 48x48, 64x64, 128x128, 256x256
- Color: Full color with transparency

### Cross-Platform (PNG)
- Format: PNG with transparency
- Size: 512x512 (high resolution)
- Color: Full color with alpha channel

## Creating Icons

To create platform-specific icons from a master PNG:

### macOS ICNS
```bash
# Create iconset directory
mkdir icon.iconset

# Convert PNG to different sizes
sips -z 16 16     icon.png --out icon.iconset/icon_16x16.png
sips -z 32 32     icon.png --out icon.iconset/icon_16x16@2x.png
sips -z 32 32     icon.png --out icon.iconset/icon_32x32.png
sips -z 64 64     icon.png --out icon.iconset/icon_32x32@2x.png
sips -z 128 128   icon.png --out icon.iconset/icon_128x128.png
sips -z 256 256   icon.png --out icon.iconset/icon_128x128@2x.png
sips -z 256 256   icon.png --out icon.iconset/icon_256x256.png
sips -z 512 512   icon.png --out icon.iconset/icon_256x256@2x.png
sips -z 512 512   icon.png --out icon.iconset/icon_512x512.png
sips -z 1024 1024 icon.png --out icon.iconset/icon_512x512@2x.png

# Create ICNS file
iconutil -c icns icon.iconset
```

### Windows ICO
```bash
# Using ImageMagick
convert icon.png -resize 256x256 -colors 256 icon.ico
```

## Usage

These assets are automatically included in the application build process and referenced in:

- Build scripts (`scripts/build-macos-binary.sh`)
- Application manifests
- Distribution packages

## License

Assets follow the same MIT license as the main application.