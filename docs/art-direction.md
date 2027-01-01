# Art Direction

Status: **approved at gate G3 on 2027-01-01.** The project owner chose style A, soft painted, and approved the school uniform.

## Rules for the approved style

| Do | Do not |
|---|---|
| Paint color with soft, low-contrast variation and faint wood grain | Use photo textures, heavy grime or strong plaster noise |
| Give furniture wide, soft bevels | Leave razor-sharp edges, or draw outlines on rooms and props |
| Use cream, light wood and muted green at home. Use off-white, pale wood and blue-gray at school | Use large areas of saturated color |
| Save saturated color for small objects such as books | Let a prop compete with a character for attention |
| Bake soft light with tinted shadows | Use black shadows or leave dark smudges in corners |
| Use MToon with thin outlines on characters, lit so that skin keeps its natural color | Let sunlight or room light burn out a character |

The samples had dark smudges where walls meet. They came from the strong default ambient occlusion effect and from separate lightmap patches. Keep the effect weak and short (0.3 strength, 0.1 m radius in `PC_Renderer`) and merge the room shell before baking.

## Style samples

The same corner was built in three styles. The scenes are local files in `unity/AssetLab/Assets/_Samples`.

| | A. Soft painted | B. Anime cel | C. Rich light novel |
|---|---|---|---|
| Scene | `Sample_A` | `Sample_B` | `Sample_C` |
| Room materials | URP Lit, painted color, faint grain | MToon, flat color in two tones | URP Lit, visible grain and plaster |
| Lines on objects | None | Thin dark brown | None |
| Edges | Wide and soft | Crisp | Narrow bevel |
| Light | Baked, soft morning | Direct only, no bake | Baked, warm and contrasted |
| Palette | Cream, light wood, muted green | Same, more saturated | Dark wood, deep green |
| Strength | Calm, easy to read, characters stand out | Closest to the anime references | Strongest atmosphere |
| Weakness | Less distinctive | Shadows look flat and lines flicker at a distance | Darker, needs more texture work |

Characters use MToon with thin outlines in every option.

## School uniform

The owner chose two character sheets from the anime credited on the image as 「冰剣の魔術師が世界を統べるⅡ」. They are references for the type of uniform only. The images must not be added to the repository.

Kept from the references as general ideas: a fitted vest over a long-sleeved white shirt, dark trousers or a pleated skirt, a tie for boys and a ribbon for girls, and dark lace-up shoes.

Changed, so that the design is our own:

| Part | Our design |
|---|---|
| Vest | Wine red, navy trim, four buttons in two rows, straight hem |
| Crest | Small original school emblem on the left chest |
| Shirt | White, plain cuffs, normal collar |
| Boys | Navy tie with one thin wine stripe, navy trousers |
| Girls | Navy ribbon, navy pleated skirt with one thin wine line near the hem, dark knee socks |
| Shoes | Dark brown lace-up shoes |

The hair, faces, accessories and poses of the reference characters must not be copied.

The project owner approved this design on 2027-01-01. The detailed character sheets follow in Phase 8 and need their own approval (G7a).
