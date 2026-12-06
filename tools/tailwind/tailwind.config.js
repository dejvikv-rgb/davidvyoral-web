/* Sestavení statického CSS (nahrazuje cdn.tailwindcss.com):
   npm i --no-save tailwindcss@3 && npx tailwindcss -c tools/tailwind/tailwind.config.js -i tools/tailwind/input.css -o tailwind.css --minify */
module.exports = {
  content: ['./index.html'],
  theme: {
    extend: {
      fontFamily: { sans: ['Inter', 'sans-serif'], display: ['Space Grotesk', 'sans-serif'] },
      colors: { midnight: '#050914', deepOcean: '#0A1226', cyanVolt: '#3B82F6', emeraldVolt: '#F5C542', mikasaYellow: '#FFD400', mikasaBlue: '#0047AB' },
    },
  },
};
