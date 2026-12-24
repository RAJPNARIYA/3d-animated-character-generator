# Options

`character.py options human` and `options animal <species>` print the live list. Anything left out gets a default. A colour can be a name (navy, mustard, coral ...) or `#RRGGBB`.

## Human

| Field | Values |
|---|---|
| `gender` | male, female |
| `age` | child, teen, young adult, adult, elderly, or a number |
| `role` | college_student, school_student, teacher, businessman, police_officer, doctor, villain, farmer, traditional, casual, athlete. Sets clothes and colours that you can override. Any other role gets casual clothes and a note, so set the outfit yourself |
| `height_cm` | 60 to 260, default by age and gender |
| `body_type` | slim, average, muscular, heavy |
| `skin_tone` | porcelain, fair, light, wheatish, tan, brown, dark, deep, or a colour |
| `face` | `shape` oval, round, square, long, heart. `nose`, `ears`, `eye_size` small, medium, large. `brows` thin, medium, thick. `mouth` small, medium, wide |
| `eye_color` | brown, dark_brown, hazel, amber, green, blue, grey, or a colour |
| `hair` | `style` short_wavy, side_part, spiky, buzz, curly, afro, bald, long_straight, bob, ponytail, bun, shoulder_wavy. `color` black, dark_brown, brown, auburn, blonde, red, grey, white, blue, pink, or a colour |
| `beard` | none, stubble, moustache, goatee, short_beard, full_beard |
| `outfit.top` | tshirt, hoodie, sweater, shirt, polo, kurta, blazer, coat, uniform, dress, tunic |
| `outfit.bottom` | jeans, trousers, leggings, shorts, skirt, none (under a dress) |
| `outfit.shoes` | sneakers, formal, boots, flats |
| `outfit.accessories` | backpack, id_card, glasses, sunglasses, cap, police_cap, tie, stethoscope, earrings, necklace, watch, belt, scarf, bindi |
| `outfit.pattern` | plain, stripes, checks, floral, dots, chest_band, with `pattern_color` |
| other outfit colours | `inner_color`, `accent_color`, `bag_color`, `hat_color` |
| `colors` | `top`, `bottom`, `shoes`, `skin`, `hair`, `eyes`, `lips` |
| `personality` | friendly, confident, shy, aggressive, nervous, mysterious, cheerful, serious, calm. Changes resting face and posture |

A sari, turban, hijab, gown and armour are not modelled. Say so, and offer the closest piece (dress, tunic, scarf) or a new garment (`extending.md`).

## Animal

| Field | Values |
|---|---|
| `species` | bear, bird, cat, cow, dog, elephant, fox, horse, leopard, lion, tiger, wolf, zebra |
| `breed` | dog: labrador, golden_retriever, german_shepherd, husky, pug, beagle, dalmatian, indie. cat: tabby, black, white, siamese, grey, calico, persian. horse: bay, chestnut, black, white, palomino, dapple_grey, pinto, arabian, shetland_pony. bird: sparrow, parrot, eagle, owl, crow, pigeon, chick, duck. cow: holstein, jersey, highland, gir. lion: male, lioness, white. tiger: bengal, white. wolf: grey, arctic, black. bear: brown, polar, black. elephant: african, asian, baby_pink |
| `gender`, `age` | male, female. baby, young, adult, old. Female and baby lions have no mane |
| `height_cm`, `size` | shoulder height, or a multiplier |
| `colors` | base, light (belly, muzzle), dark (markings), mane, eyes, nose, hoof, horn, collar |
| `pattern` | solid, belly, saddle, tabby, tiger, patches, points, socks, spots, dapple, husky, mask |
| `personality` | see `options`. Sets the resting expression |
| `proportions` | any number from `shape`, below |

Proportions that matter most when matching a reference (heights are relative to the shoulder = 1):

- `leg` leg length, `length` body length, `chest_w`, `chest_h`, `belly`, `tuck` (waist), `rump`, `limb` (leg thickness)
- `neck_len`, `neck_angle` (0 forward, 90 upright), `head` (head size), `head_up`, `head_fwd`
- `muzzle`: `len`, `drop` (degrees down), `r0` and `r1` (thickness at face and nose)
- `ear`: `type` point, flop or round, `size`, `w`. `tail`: `type`, `len`, `angle`, `curl`, `r`
- `eye.size`, `mane` none, horse or lion

Example, a stocky short-legged dog: `"proportions": {"leg": 0.42, "chest_w": 0.23, "head": 0.36, "muzzle": {"len": 0.5}}`

## Environments

campus, desert, farm, forest, grassland, indoor, jungle, street, studio
