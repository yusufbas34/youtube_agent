import {Config} from '@remotion/cli/config';

Config.setVideoImageFormat('jpeg');
Config.setOverwriteOutput(true);
// Sandbox/Railway container'da ayrı bir Chrome indirmeye gerek kalmasın diye
// zaten kurulu olan Chromium'u kullanmayı dener; yoksa Remotion kendi
// indirdiği headless shell'e düşer (render_scene.js içinde ayrıca ele alınır).
