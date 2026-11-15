"""Native iOS window around the shared local Python application (device validation pending)."""
import asyncio
import sys
from pathlib import Path
import toga
from toga.style import Pack
from . import _runtime


class FitLife(toga.App):
    def startup(self):
        self.main_window = toga.MainWindow(title=self.formal_name)
        self.main_window.content = toga.Label('Preparando tu espacio privado…')
        self.main_window.show()
        asyncio.get_event_loop().create_task(self.prepare())

    async def prepare(self):
        try:
            origin = await asyncio.to_thread(_runtime.start, str(self.paths.data),
                                             str(Path(__file__).with_name('_backend.zip')))
            self.origin = origin
            self.web = toga.WebView(on_navigation_starting=self.navigation, style=Pack(flex=1))
            if sys.platform == 'ios':
                from .native_bridge import install
                self.host_bridge = install(self)
            self.web.url = origin + '/'
            self.main_window.content = self.web
        except Exception:
            self.main_window.content = toga.Label('No se pudo iniciar FitLife local. Revisa esta compilación antes de distribuirla.')

    def navigation(self, widget, url, **kwargs):
        return url.startswith(self.origin + '/')


def main():
    return FitLife('FitLife', 'com.fitlife.offline.fitlife-mobile')
