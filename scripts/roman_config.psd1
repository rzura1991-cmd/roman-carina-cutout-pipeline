@{
    TargetName        = "Gum 31 (Carina Nebula)"
    RA                = 158.7438
    Dec               = -58.6254
    CutoutSizePx      = 200
    DetectionSNR      = 2.6
    SearchRadiusArcsec = 3.0
    IRCatalogs        = "GLIMPSE,AllWISE"
    OutputDirectory   = ".\roman_pixel_586797_outputs"
    RequiredPython    = ".\roman-env\Scripts\python.exe"
    RequiredPackages  = @("astropy", "photutils", "astroquery", "reproject", "gwcs")
}