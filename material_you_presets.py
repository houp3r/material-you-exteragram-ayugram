from base_plugin import BasePlugin

__id__ = "material_you_presets"
__name__ = "Material You Presets"
__version__ = "0.2.0"
__description__ = "Material You palette presets + Android 12+ system Monet reader"
__author__ = "Developer"

COLOR_PRESETS = {
    "monet_system": {
        "title": "System Monet (Android 12+)",
        "use_system_monet": True,
        "colors": {},
    },
    "ocean_material": {
        "title": "Ocean Material",
        "use_system_monet": False,
        "colors": {
            "primary": 0xFF0061A4,
            "on_primary": 0xFFFFFFFF,
            "primary_container": 0xFFD1E4FF,
            "on_primary_container": 0xFF001D36,
            "surface": 0xFFFDFCFF,
            "on_surface": 0xFF1A1C1E,
        },
    },
    "emerald_dark": {
        "title": "Emerald Dark",
        "use_system_monet": False,
        "colors": {
            "primary": 0xFF4FD8EB,
            "on_primary": 0xFF00363D,
            "primary_container": 0xFF004F58,
            "on_primary_container": 0xFF97F0FF,
            "surface": 0xFF121417,
            "on_surface": 0xFFE2E2E6,
        },
    },
    "rose_quartz": {
        "title": "Rose Quartz",
        "use_system_monet": False,
        "colors": {
            "primary": 0xFF984061,
            "on_primary": 0xFFFFFFFF,
            "primary_container": 0xFFFFD9E2,
            "on_primary_container": 0xFF3E001D,
            "surface": 0xFFFFFBFF,
            "on_surface": 0xFF201A1B,
        },
    },
}


class MaterialYouPresetsPlugin(BasePlugin):
    def on_plugin_load(self):
        self.active_preset_key = "monet_system"
        self.active_palette = {}
        self.log(f"{__name__} v{__version__} loaded")
        self.apply_preset(self.active_preset_key)

    def on_plugin_unload(self):
        self.active_palette = {}
        self.log(f"{__name__} unloaded")

    def list_presets(self):
        """Возвращает доступные пресеты в виде (ключ, название)."""
        return [(key, data["title"]) for key, data in COLOR_PRESETS.items()]

    def apply_preset(self, preset_key: str):
        """Применяет выбранный пресет или считывает системную палитру Monet."""
        preset = COLOR_PRESETS.get(preset_key)
        if not preset:
            self.log(f"Unknown preset: {preset_key}")
            return False

        self.active_preset_key = preset_key

        if preset["use_system_monet"]:
            sys_colors = self._read_system_monet_colors()
            if sys_colors:
                self.active_palette = sys_colors
                self.log(f"Applied preset '{preset['title']}' with system Monet colors")
            else:
                self.active_palette = dict(COLOR_PRESETS["ocean_material"]["colors"])
                self.log("System Monet unavailable; fell back to 'Ocean Material'")
        else:
            self.active_palette = dict(preset["colors"])
            self.log(f"Applied preset '{preset['title']}'")

        self._sync_with_theme_engine(self.active_palette)
        return True

    def _read_system_monet_colors(self):
        """Читает системные цвета Android 12+ (API 31+) через Java-мост."""
        try:
            from android.os import Build
            from java import jclass

            if Build.VERSION.SDK_INT < 31:
                return None

            ApplicationLoader = jclass("org.telegram.messenger.ApplicationLoader")
            ContextCompat = jclass("androidx.core.content.ContextCompat")
            RColor = jclass("android.R$color")

            context = ApplicationLoader.applicationContext
            if context is None:
                return None

            return {
                "primary": ContextCompat.getColor(context, RColor.system_accent1_600),
                "on_primary": ContextCompat.getColor(context, RColor.system_neutral1_50),
                "primary_container": ContextCompat.getColor(context, RColor.system_accent1_100),
                "on_primary_container": ContextCompat.getColor(context, RColor.system_accent1_900),
                "surface": ContextCompat.getColor(context, RColor.system_neutral1_50),
                "on_surface": ContextCompat.getColor(context, RColor.system_neutral1_900),
            }
        except Exception as e:
            self.log(f"Error reading system Monet colors: {e}")
            return None

    def _sync_with_theme_engine(self, palette: dict):
        """Точка подключения к системе тем exteraGram / Xposed-хукам."""
        self._last_synced_count = len(palette)
