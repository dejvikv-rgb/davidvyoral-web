/* Statické CSS pro preview.html (nahrazuje cdn.tailwindcss.com – žádné generování CSS v prohlížeči):
   npm i --no-save tailwindcss@3 && npx tailwindcss -c tools/tailwind/preview.config.js -i tools/tailwind/input.css -o preview-tailwind.css --minify
   Po přidání nových Tailwind tříd do preview.html je potřeba CSS znovu sestavit. */
module.exports = {
  content: ['./preview.html'],
  theme: {
    extend: {
      fontFamily: { sans: ['Inter', 'sans-serif'], display: ['Space Grotesk', 'sans-serif'] },
      colors: { midnight: '#050914', deepOcean: '#0A1226', cyanVolt: '#06B6D4', emeraldVolt: '#10B981', mikasaYellow: '#FFD400', mikasaBlue: '#0047AB' },
    },
  },
};
