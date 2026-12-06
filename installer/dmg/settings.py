import os

src = defines["src"]
files = [os.path.join(src, f) for f in ("VietDict.pkg", "README.txt", "Install.command")]
background = defines["background"]
format = "ULFO"
filesystem = "HFS+"
window_rect = ((200, 140), (640, 470))
icon_size = 80
text_size = 13
show_status_bar = show_tab_view = show_toolbar = show_pathbar = show_sidebar = False
default_view = "icon-view"
icon_locations = {
    "VietDict.pkg": (190, 205),
    "README.txt": (250, 330),
    "Install.command": (390, 330),
}
