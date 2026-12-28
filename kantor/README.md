# Ngantor

A first person walk through an empty office, for laptop and phone browsers. Sit on anything, use everything. Play it at https://fikriafk.github.io/portofolio/ngantor/ (the folder `ngantor/` on `main` is the output of `npm run build`).

- `tools/` builds the place in Python. `textures.py` paints the surfaces, `geo.py` and `things.py` model the furniture, `office.py` puts it on the floor plan, `bake.py` computes the light with Blender Cycles, `sky.py` renders the invented city outside, and `export.py` packs it all into `public/`.
- `src/` is the game: three.js on WebGL 2, with one material that reads the baked light, sharp sun through a shadow map, room reflections and a mirrored floor.

```
npm install
npm run dev
npm run build
```

To rebuild the office data (needs `bpy`, `numpy`, `pillow` and an unpacked `oidn` package):

```
cd tools
python textures.py
for s in uv "sky 72" "lamp 72" "sun 56"; do python bake.py /path/raw $s; done
python sky.py /path/sky 2880
python export.py /path/raw /path/oidn
```

Laptop: WASD, Shift to run, mouse to look, E and Q to use, F for what you hold, R to put down, G to throw, C to sit or stand, T for the time of day, Tab for the list. Phone: left thumb walks, right side looks, tap a thing or its button.

There are no people in it, no company name and no logos. The view, the papers and the screens are made up.
