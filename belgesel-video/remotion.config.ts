import {Config} from '@remotion/cli/config';
// Bulut ortamında hazır Chromium'u kullan (varsa)
import {existsSync} from 'fs';
if (existsSync('/opt/pw-browsers/chromium')) Config.setBrowserExecutable('/opt/pw-browsers/chromium');
Config.setVideoImageFormat('jpeg');
