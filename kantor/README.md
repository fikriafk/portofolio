# Ngantor

A walk through an office with people in it, for laptop and phone browsers. Choose who you are, sit on anything, use everything, and spend time with the others. Play it at https://fikriafk.github.io/portofolio/ngantor/ (the folder `ngantor/` on `main` is the output of `npm run build`).

- `tools/` builds the place in Python. `textures.py` paints the surfaces, `geo.py` and `things.py` model the furniture, `office.py` puts it on the floor plan, `bake.py` computes the light with Blender Cycles, `sky.py` renders the invented city outside, and `export.py` packs it all into `public/`.
- `patch.py` works out the light again only where the furniture changed: seconds instead of half an hour.
- `heads.py` and `people.py` make the people: heads from a scanned base shape, bodies and clothes sculpted as distance fields, painted face sheets. They pack into `orang.bin` (the eleven you can be) and `rekan.bin` (invented colleagues).
- `src/` is the game: three.js on WebGL 2, with one material that reads the baked light, sharp sun through a shadow map, room reflections and a mirrored floor. `life.js` is everybody's day, `jail.js` the horseplay, `net.js` playing together.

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

To rebuild the people (also needs `scipy`, `numba` and the ICT Face Model Light): `python heads.py`, then `python people.py`. Both read the model, the measured proportions and the cache from the folders in `ICT`, `FITS` and `CACHE`. The measurements are not in this repository.

Laptop: WASD, Shift to run, mouse to look, E and Q to use, F for what you hold, R to put down, G to throw, C to sit or stand, T for the time of day, V to see yourself from behind, Tab for the list. Phone: left thumb walks, right side looks, tap a thing or its button.

Near somebody there are three more: 1 for a punch, 2 for a tug at the hair (a knock on the head for whoever wears a headscarf; scarves are never touched), 3 for a bottle. It is slapstick: a black eye, a lump, stars, no blood. They hit back, say sorry and it heals.

## Together

"Main bareng teman" makes a room and a link. Whoever opens the link is in the same office and picks a character nobody else has; the rest stay colleagues. There is no server: the browsers find each other through public Nostr relays, where they leave encrypted notes, and then talk directly over WebRTC with [Trystero](https://github.com/dmotz/trystero). Each browser looks after its own player, and the one who came in first runs the colleagues; when they leave or look away, the next one takes over. Two who cannot reach each other hear each other through a third. A network that blocks direct connections altogether needs a TURN server, which this does not have.

The eleven you can be are stylised likenesses of real colleagues, made with nothing but measured proportions and colours: no photograph is in the game or in this repository. The other colleagues are invented. What people say is made up, and so are the view, the papers and the screens. There is no company name and there are no logos.

## Credits

The head shapes start from the [ICT Face Model Light](https://github.com/ICT-VGL/ICT-FaceKit) by the USC Institute for Creative Technologies, used under the MIT licence:

> MIT License
>
> Copyright (c) 2020 USC Institute for Creative Technologies
>
> Permission is hereby granted, free of charge, to any person obtaining a copy
> of this software and associated documentation files (the "Software"), to deal
> in the Software without restriction, including without limitation the rights
> to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
> copies of the Software, and to permit persons to whom the Software is
> furnished to do so, subject to the following conditions:
>
> The above copyright notice and this permission notice shall be included in all
> copies or substantial portions of the Software.
>
> THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
> IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
> FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
> AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
> LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
> OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
> SOFTWARE.
