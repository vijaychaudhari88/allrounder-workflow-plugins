import fs from 'fs';
import path from 'path';
import { fileURLToPath } from 'url';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const SKILLS_DIR = path.resolve(__dirname, '../../skills');

function listAllrounderSkills() {
  if (!fs.existsSync(SKILLS_DIR)) return [];
  return fs
    .readdirSync(SKILLS_DIR, { withFileTypes: true })
    .filter((d) => d.isDirectory() && fs.existsSync(path.join(SKILLS_DIR, d.name, 'SKILL.md')))
    .map((d) => ({
      name: d.name,
      path: path.join(SKILLS_DIR, d.name, 'SKILL.md'),
    }));
}

export const AllrounderPlugin = async () => ({
  config: async (config) => {
    config.skills = config.skills || [];
    for (const skill of listAllrounderSkills()) {
      if (!config.skills.some((s) => s === skill.path || s?.path === skill.path)) {
        config.skills.push(skill.path);
      }
    }
    return config;
  },
});

export default {
  id: 'allrounder-workflow',
  setup(ctx) {
    if (ctx?.skill?.transform) {
      for (const skill of listAllrounderSkills()) {
        ctx.skill.transform(skill.path);
      }
    }
  },
};
