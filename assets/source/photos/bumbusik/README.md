# Her nine photos from the ship (`photo-bumbusik-1` to `-9`)

The user's own photos of her on the Norwegian Sun (`reference/photos/Bumbusik/*.heic`, copied from the shared folder's,
git-ignored, never committed), redrawn by PixelLab `image_to_pixelart` at 168 x 224 (the size of La Cucina's and the
lifeboat's photos), 2026-12-02. **Each time a flash catches her** (the Photo Studio's on deck 6, the photographer's on deck
5) she poses for her second, then one of them opens in its gold frame (`library.panel`, as a photo slot's), until a key: a
shuffled round of all nine before any comes again, shuffled at the first catch, not saved (`story.nextPhoto`, the user:
"Lazy shuffling on a first photo taken in a gameplay is enough"). Built into `assets/ship/photos/bumbusik-<n>.png`.

**How they were made.** Each photo sent whole; at first at 432 x 576, then (the user, after photo 1: "send at full detail in
any case") at 1536 x 2048, three ways each (redrawn seed 7, redrawn seed 21, faithful 200), more seeds where the user said
"redo". The converter makes up a face of its own where the face is small (9 to 10 px wide at this size in a full-length
photo): two photos were cropped closer before converting (5 and 7, the user's word for each only; crop B: her face about
20 px), the style dial (`text_guidance_scale`, 8 by default) lowered for photo 9 and again for 5; written instructions
are not taken by this converter, and pro flash with one ("keep her face exactly") chose 92 x 122 and blurred it. Every
take is kept here, `p<n>-<take>.png`; the jobs in `jobs.txt`.

| Photo | Place (her file) | Used |
|---|---|---|
| 1 | deck 11, the front (`deck_11_front (2)`) | `p1-big-r7.png`, full detail (1536 x 2048), redrawn, seed 7 |
| 2 | deck 11, the front (`deck_11_front`) | `p2-big-r21.png`, full detail (1536 x 2048), redrawn, seed 21 |
| 3 | deck 11, by the pool (`deck_11_open_area_by_the_pool (1)`) | `p3-big-r7.png`, full detail (1536 x 2048), redrawn, seed 7 |
| 4 | deck 12, the side (`deck_12_side_area`) | `p4-big-r13.png`, full detail (1536 x 2048), redrawn, seed 13 |
| 5 | deck 6, at sunset (`deck_6 (1)`) | `p5-cropB-r1.png`, crop B, redrawn, seed 1: **the user's Paint edit of it, `p5-by-hand.png`** (20 px: the shirt and the thing in her hand) |
| 6 | deck 6, under the lifeboats (`deck_6 (4)`) | `p6-big-r3.png`, full detail (1536 x 2048), redrawn, seed 3 |
| 7 | deck 6, the promenade (`deck_6_promenade (2)`) | `p7-big-r42.png`, full detail (1536 x 2048), redrawn, seed 42, **its lifeboat's lettering set in clean** by `letters.py` |
| 8 | the aft stairs (`stairs_aft (1)`) | `p8-big-r3.png`, full detail (1536 x 2048), redrawn, seed 3 |
| 9 | the aft stairs (`stairs_aft (2)`) | `p9-big-r5-g3.png`, full detail (1536 x 2048), redrawn, seed 5, dial 3 |

**Photo 5 is the user's file:** `p5-by-hand.png`, their Paint edit of take `p5-cropB-r1.png` at 1x (fully opaque, no empty
colour), **never written by a tool**; copied as it is to `assets/ship/photos/bumbusik-5.png`.

**Photo 7's lettering:** the take wrote "NARV GIAK SUN" on the lifeboat; `python assets/source/photos/bumbusik/letters.py`
paints the old letters out with the hull's colour beside them and sets "NORW" and "EGIAN SUN" either side of the davit's arm
in 7 px pixel capitals of the take's own black (the arm across those rows rebuilt from its row just above), and writes
`assets/ship/photos/bumbusik-7.png` from `p7-big-r42.png` (the user: "Yes, fix the NORWEGIAN SUN lettering").

The others are the takes as generated, copied. 150 generations in all (most of them the user's redos; every job below).

| Photo | Take | Job id |
|---|---|---|
| 1 | `p1-r7.png` (432 x 576 (superseded), redrawn, seed 7) | 8f7500b0-d339-4ae8-9fac-d0905e20fcb2 |
| 2 | `p2-r7.png` (432 x 576 (superseded), redrawn, seed 7) | 5939e700-927d-44c3-94ea-da2976f3b041 |
| 3 | `p3-r7.png` (432 x 576 (superseded), redrawn, seed 7) | 7c14ede3-9dcd-47da-9c1b-282c0a6cc6f0 |
| 4 | `p4-r7.png` (432 x 576 (superseded), redrawn, seed 7) | 56534c70-9f8e-44fb-abf3-2d60d540651d |
| 5 | `p5-r7.png` (432 x 576 (superseded), redrawn, seed 7) | df01225e-fff9-4288-819c-436b8de49276 |
| 6 | `p6-r7.png` (432 x 576 (superseded), redrawn, seed 7) | 7abcc1bd-a39a-4464-956a-c337bc8ab213 |
| 7 | `p7-r7.png` (432 x 576 (superseded), redrawn, seed 7) | f533864e-8b60-41a3-82c8-06d7068b2e9f |
| 8 | `p8-r7.png` (432 x 576 (superseded), redrawn, seed 7) | b9b6e5e7-47fd-4162-a786-c988c40cedee |
| 9 | `p9-r7.png` (432 x 576 (superseded), redrawn, seed 7) | 9976d0fe-6c1c-40a5-89c9-4cec19547afa |
| 1 | `p1-r21.png` (432 x 576 (superseded), redrawn, seed 21) | e3d8f207-cd13-4716-96cf-90fcff5701ac |
| 2 | `p2-r21.png` (432 x 576 (superseded), redrawn, seed 21) | c0f83da5-ba6d-43e3-b7c1-4fe9e4365c47 |
| 3 | `p3-r21.png` (432 x 576 (superseded), redrawn, seed 21) | 34d94576-b27e-4a86-98c0-116682e9f2c8 |
| 4 | `p4-r21.png` (432 x 576 (superseded), redrawn, seed 21) | 36bf2279-a237-4ac7-90be-cd6eacd7a42a |
| 5 | `p5-r21.png` (432 x 576 (superseded), redrawn, seed 21) | 95f01ddf-4b17-4027-b7ba-9b82cbb8553c |
| 6 | `p6-r21.png` (432 x 576 (superseded), redrawn, seed 21) | 3a926403-11e3-4734-9be8-8a3a645c6d41 |
| 7 | `p7-r21.png` (432 x 576 (superseded), redrawn, seed 21) | 072d10d8-1271-4f6b-b6c1-59f0c43d54d3 |
| 8 | `p8-r21.png` (432 x 576 (superseded), redrawn, seed 21) | 759be948-f57a-4679-8bc9-86ffa6127709 |
| 9 | `p9-r21.png` (432 x 576 (superseded), redrawn, seed 21) | 664ff028-5999-4659-b465-05d6c5206fa1 |
| 1 | `p1-f200.png` (432 x 576 (superseded), faithful 200) | 1aab9008-4f4c-4156-8b5e-54782045a374 |
| 2 | `p2-f200.png` (432 x 576 (superseded), faithful 200) | 439583e6-1659-4680-ab49-6e2914c00c97 |
| 3 | `p3-f200.png` (432 x 576 (superseded), faithful 200) | f8a29334-0c70-49c7-b17f-b22958199a7d |
| 4 | `p4-f200.png` (432 x 576 (superseded), faithful 200) | aa34d1f4-77b2-4167-a48c-b586d5343580 |
| 5 | `p5-f200.png` (432 x 576 (superseded), faithful 200) | 326c065c-d0cd-4376-b016-d993eb3b8e7f |
| 6 | `p6-f200.png` (432 x 576 (superseded), faithful 200) | fa8419df-e906-4cb5-91df-ec0c4e4106c2 |
| 7 | `p7-f200.png` (432 x 576 (superseded), faithful 200) | 21328268-adbc-4e36-944a-2a2563c666fb |
| 8 | `p8-f200.png` (432 x 576 (superseded), faithful 200) | 88e6290a-1684-41be-a38c-729ec555d53f |
| 9 | `p9-f200.png` (432 x 576 (superseded), faithful 200) | 8aa9e6fa-b340-40dc-8119-a18d832165c7 |
| 1 | `p1-big-r7.png` (full detail (1536 x 2048), redrawn, seed 7) | e36c5391-4cb4-4439-ae52-51f5af889a00 |
| 1 | `p1-big-r3.png` (full detail (1536 x 2048), redrawn, seed 3) | c0ed924c-1539-4fb8-8e6e-31dbb69b0de3 |
| 1 | `p1-big-r11.png` (full detail (1536 x 2048), redrawn, seed 11) | 86ff1c05-135b-4556-a9d6-b4610d3d2145 |
| 1 | `p1-big-r42.png` (full detail (1536 x 2048), redrawn, seed 42) | a649d21f-7f02-49d4-afa3-e765e47ef79a |
| 1 | `p1-r3.png` (432 x 576 (superseded), redrawn, seed 3) | 4db3b076-7d03-49c9-97e3-31d83ed9048e |
| 1 | `p1-r11.png` (432 x 576 (superseded), redrawn, seed 11) | 8519e0dc-2d1e-400c-82d8-771656e7442c |
| 1 | `p1-r42.png` (432 x 576 (superseded), redrawn, seed 42) | 320884c5-a254-4a78-bff1-f6c2c337180e |
| 1 | `p1-r99.png` (432 x 576 (superseded), redrawn, seed 99) | ab7043f8-e0fc-498f-ae5e-ef4578093eef |
| 2 | `p2-big-r7.png` (full detail (1536 x 2048), redrawn, seed 7) | fd3ccc67-231c-4a0f-a8b6-445aedf50a7e |
| 3 | `p3-big-r7.png` (full detail (1536 x 2048), redrawn, seed 7) | 902d571b-8a73-430d-8506-fbe06bf68543 |
| 4 | `p4-big-r7.png` (full detail (1536 x 2048), redrawn, seed 7) | 00e16a33-84dd-4db9-aa19-b82edae19fd3 |
| 5 | `p5-big-r7.png` (full detail (1536 x 2048), redrawn, seed 7) | 68e72da5-b0ba-4ff1-b65e-aca15556d5b0 |
| 6 | `p6-big-r7.png` (full detail (1536 x 2048), redrawn, seed 7) | 2f129c7b-ba09-4a8d-95ca-96b6f163fa69 |
| 7 | `p7-big-r7.png` (full detail (1536 x 2048), redrawn, seed 7) | b2e58653-04f1-4764-a84e-3ff88228b974 |
| 8 | `p8-big-r7.png` (full detail (1536 x 2048), redrawn, seed 7) | e3982e40-279a-4c02-97ac-0efe3f0ca94c |
| 9 | `p9-big-r7.png` (full detail (1536 x 2048), redrawn, seed 7) | df65ba29-b989-42d4-8cef-8bb5f584d9f8 |
| 2 | `p2-big-r21.png` (full detail (1536 x 2048), redrawn, seed 21) | 35279495-7553-4841-a1c7-b41b1842360e |
| 3 | `p3-big-r21.png` (full detail (1536 x 2048), redrawn, seed 21) | 7a9e3d28-4d0a-4dbd-9012-8d7938374944 |
| 4 | `p4-big-r21.png` (full detail (1536 x 2048), redrawn, seed 21) | e511d1c8-694f-4924-822b-b519252f522b |
| 5 | `p5-big-r21.png` (full detail (1536 x 2048), redrawn, seed 21) | ebb9e999-c56a-4a06-9c37-c280c479c395 |
| 6 | `p6-big-r21.png` (full detail (1536 x 2048), redrawn, seed 21) | c810140b-38f2-41c7-a395-06595d9998cf |
| 7 | `p7-big-r21.png` (full detail (1536 x 2048), redrawn, seed 21) | 39eefafc-a7e5-47c3-aba4-e3777d084467 |
| 8 | `p8-big-r21.png` (full detail (1536 x 2048), redrawn, seed 21) | a4f8bace-1daf-470b-a831-c0c153c30a83 |
| 9 | `p9-big-r21.png` (full detail (1536 x 2048), redrawn, seed 21) | b4f1fae2-72f8-4adb-b1c9-9e90487d4854 |
| 2 | `p2-big-f200.png` (full detail (1536 x 2048), faithful 200) | 652e7b2c-73f5-46aa-b5c0-eb4a7083a0cf |
| 3 | `p3-big-f200.png` (full detail (1536 x 2048), faithful 200) | 1a706cbe-2898-435f-8aad-2d1cf120a11c |
| 4 | `p4-big-f200.png` (full detail (1536 x 2048), faithful 200) | 58eae485-f988-49cc-9aa4-c5560c99fa9b |
| 5 | `p5-big-f200.png` (full detail (1536 x 2048), faithful 200) | 53d0892f-a1e4-4636-9abe-8d64509a9e5b |
| 6 | `p6-big-f200.png` (full detail (1536 x 2048), faithful 200) | fb4b8510-3d5e-429d-84db-c5317d775f9d |
| 7 | `p7-big-f200.png` (full detail (1536 x 2048), faithful 200) | 511a0d51-a280-42d1-901c-d7120d9c2f5e |
| 8 | `p8-big-f200.png` (full detail (1536 x 2048), faithful 200) | 87f6846f-6f5d-410c-b268-ce17c72bfddc |
| 9 | `p9-big-f200.png` (full detail (1536 x 2048), faithful 200) | 8e80eee8-c44c-41b9-9097-1c5287f293be |
| 4 | `p4-big-r3.png` (full detail (1536 x 2048), redrawn, seed 3) | db35fd8d-c120-4049-9f24-aa249c0c0cd0 |
| 4 | `p4-big-r11.png` (full detail (1536 x 2048), redrawn, seed 11) | b28b76a6-27c3-4654-85ad-e441620ca26e |
| 4 | `p4-big-r42.png` (full detail (1536 x 2048), redrawn, seed 42) | d8be9bdb-1c1d-4b3e-9738-a504129afba6 |
| 4 | `p4-big-r99.png` (full detail (1536 x 2048), redrawn, seed 99) | d75ff322-481e-4236-b745-dd8830b0e783 |
| 4 | `p4-big-r5.png` (full detail (1536 x 2048), redrawn, seed 5) | 3c2dbdad-5ac4-4958-8a49-0995bac7249d |
| 4 | `p4-big-r13.png` (full detail (1536 x 2048), redrawn, seed 13) | de823547-e232-4ee7-901e-bec5ce81175d |
| 4 | `p4-big-f120.png` (full detail (1536 x 2048), faithful 120) | 3b833d79-e9f8-459f-835f-9f0d7bda1431 |
| 5 | `p5-big-r3.png` (full detail (1536 x 2048), redrawn, seed 3) | 42edc88f-935f-4a21-8192-086de8ecf992 |
| 5 | `p5-big-r11.png` (full detail (1536 x 2048), redrawn, seed 11) | 97b3bcf0-1524-44a4-845c-edaace4c2f7a |
| 5 | `p5-big-r42.png` (full detail (1536 x 2048), redrawn, seed 42) | 4b2953b6-6058-40db-828d-cd9d4e4f62d6 |
| 5 | `p5-big-r99.png` (full detail (1536 x 2048), redrawn, seed 99) | c6379fb3-6758-48dd-ad24-2e4771ddcfbd |
| 5 | `p5-big-r5.png` (full detail (1536 x 2048), redrawn, seed 5) | 7c093254-29a2-4753-9fd2-3b93eda978ae |
| 5 | `p5-big-r13.png` (full detail (1536 x 2048), redrawn, seed 13) | ef0712e7-734f-4ac3-9e7a-e6c83e42e263 |
| 5 | `p5-big-f120.png` (full detail (1536 x 2048), faithful 120) | bf43a959-0f92-4722-9bdb-1acfeadaddf5 |
| 5 | `p5-pro-blocks.png` (pro flash (6 generations), its own size) | 7caafbed-1415-40f5-83f2-439d4a3776de |
| 5 | `p5-pro-full.png` (pro flash (6 generations), its own size) | 1fc61221-fa19-48bd-84ca-28ad8dee3f90 |
| 5 | `p5-cropB-r7.png` (crop B, redrawn, seed 7) | 6ec5bb2a-0cf5-4083-8353-eff34081f4cc |
| 5 | `p5-cropB-r21.png` (crop B, redrawn, seed 21) | c7314bb9-4d11-4105-8708-05cbde65a97a |
| 5 | `p5-cropB-f200.png` (crop B, faithful 200) | 87baeedc-bb16-4d6e-a5ab-57093ac28988 |
| 5 | `p5-cropB-r3.png` (crop B, redrawn, seed 3) | 30ef2a95-530c-42e8-9dca-12b3a7ba2696 |
| 5 | `p5-cropB-r11.png` (crop B, redrawn, seed 11) | 93109916-b82d-4b09-a09f-20830a6660ca |
| 5 | `p5-cropB-r42.png` (crop B, redrawn, seed 42) | 2c4a5cf3-22ad-4e04-9117-20755c65ec94 |
| 5 | `p5-cropB-r99.png` (crop B, redrawn, seed 99) | d8819546-71d2-46eb-a56a-bcc3dc95fc41 |
| 5 | `p5-cropB-r5.png` (crop B, redrawn, seed 5) | dce845de-f51e-4e27-900e-96fa7d5d513e |
| 5 | `p5-cropB-r13.png` (crop B, redrawn, seed 13) | 203e68a4-862a-43ac-bd2a-a25aded93a76 |
| 5 | `p5-cropB-f120.png` (crop B, faithful 120) | 37199c88-41f1-48e0-bbba-64b2ab3ea025 |
| 6 | `p6-big-r3.png` (full detail (1536 x 2048), redrawn, seed 3) | e0fa8565-666b-453f-b4d1-286caa79e7dc |
| 6 | `p6-big-r11.png` (full detail (1536 x 2048), redrawn, seed 11) | eae8fe3e-085a-4d67-86a9-d7bf18d0191e |
| 6 | `p6-big-r42.png` (full detail (1536 x 2048), redrawn, seed 42) | 73befa72-2a69-4dfb-b365-4a02a611dc04 |
| 6 | `p6-big-r99.png` (full detail (1536 x 2048), redrawn, seed 99) | a753bd52-8d33-4f5f-b4b7-4e7a3683fa3d |
| 6 | `p6-big-r5.png` (full detail (1536 x 2048), redrawn, seed 5) | 647425fa-b0fd-4705-a679-f7b402f34e8a |
| 6 | `p6-big-r13.png` (full detail (1536 x 2048), redrawn, seed 13) | 2e19f6c3-1f8c-4153-8232-c00ce233fc95 |
| 6 | `p6-big-f120.png` (full detail (1536 x 2048), faithful 120) | afe1f525-270c-4fd4-8b39-c3581ceb233e |
| 7 | `p7-cropA-r7.png` (crop A, redrawn, seed 7) | 4374dacc-6cce-41fa-b948-f04c57e913fd |
| 7 | `p7-cropA-r21.png` (crop A, redrawn, seed 21) | 3f6ede27-d1df-4914-8393-74790bd2e9ee |
| 7 | `p7-cropA-r3.png` (crop A, redrawn, seed 3) | 588b8eab-7a57-4228-946f-2981539418af |
| 7 | `p7-cropA-r13.png` (crop A, redrawn, seed 13) | 8fa4d71f-0788-4d1a-9c30-724aa1eb99f6 |
| 7 | `p7-cropB-r7.png` (crop B, redrawn, seed 7) | 06d1e07d-4236-468b-97b7-e4bcdd6862b1 |
| 7 | `p7-cropB-r21.png` (crop B, redrawn, seed 21) | 2c44e093-8455-483c-b7a6-b320407129ea |
| 7 | `p7-cropB-r3.png` (crop B, redrawn, seed 3) | 4672358a-ae47-47ab-a260-128d93d26d45 |
| 7 | `p7-cropB-r13.png` (crop B, redrawn, seed 13) | 82c6bfc2-5362-437b-a65e-31de019dd114 |
| 7 | `p7-big-r3.png` (full detail (1536 x 2048), redrawn, seed 3) | ab32832b-75aa-45a2-94e9-da6c1414f668 |
| 7 | `p7-big-r11.png` (full detail (1536 x 2048), redrawn, seed 11) | 8ba76de5-dcb5-415a-86ca-c1e0f5122a45 |
| 7 | `p7-big-r42.png` (full detail (1536 x 2048), redrawn, seed 42) | c27ebdac-71d2-440a-ae77-45ec7e86e880 |
| 7 | `p7-big-r99.png` (full detail (1536 x 2048), redrawn, seed 99) | e720e408-df0f-47ef-ba80-5d9e67ebd8c5 |
| 7 | `p7-big-r5.png` (full detail (1536 x 2048), redrawn, seed 5) | 24a86da1-ff44-4a17-bbf3-9245d2064469 |
| 7 | `p7-big-r13.png` (full detail (1536 x 2048), redrawn, seed 13) | 270f1db2-33ee-4c1b-a4df-5af099d11e3c |
| 7 | `p7-big-f120.png` (full detail (1536 x 2048), faithful 120) | 41cabbc7-35b9-4232-a28d-0d75de44a193 |
| 8 | `p8-big-r3.png` (full detail (1536 x 2048), redrawn, seed 3) | 58957617-cb51-4084-b43f-02cbc1f31767 |
| 8 | `p8-big-r11.png` (full detail (1536 x 2048), redrawn, seed 11) | 1dce608c-7b70-45d7-ace8-00fd63c514ba |
| 8 | `p8-big-r42.png` (full detail (1536 x 2048), redrawn, seed 42) | 9ef51d6f-2546-4516-a25b-a3dc28920543 |
| 8 | `p8-big-r99.png` (full detail (1536 x 2048), redrawn, seed 99) | f219ab73-949a-47b8-8507-3bb9d30d4f2f |
| 8 | `p8-big-r5.png` (full detail (1536 x 2048), redrawn, seed 5) | 29150927-071b-4c7a-ab68-b679aee8489c |
| 8 | `p8-big-r13.png` (full detail (1536 x 2048), redrawn, seed 13) | bbf91cdb-456f-42bf-9369-4a3fb35f6a6e |
| 8 | `p8-big-f120.png` (full detail (1536 x 2048), faithful 120) | ef60e6ab-8da6-4f30-aab1-b68d5052464a |
| 9 | `p9-big-r3.png` (full detail (1536 x 2048), redrawn, seed 3) | a0760de4-768c-4ff1-9a4e-7c92fbd43e78 |
| 9 | `p9-big-r11.png` (full detail (1536 x 2048), redrawn, seed 11) | 5d32a2ce-ca77-43af-96ac-1e2360b47f0e |
| 9 | `p9-big-r42.png` (full detail (1536 x 2048), redrawn, seed 42) | e64646d0-832a-44c4-b232-22ae1cecfcd1 |
| 9 | `p9-big-r99.png` (full detail (1536 x 2048), redrawn, seed 99) | 1dc43e22-c0c5-46a0-879c-119cf57b5625 |
| 9 | `p9-big-r5.png` (full detail (1536 x 2048), redrawn, seed 5) | 79aeb192-dbca-477d-9258-546840f54b2e |
| 9 | `p9-big-r13.png` (full detail (1536 x 2048), redrawn, seed 13) | 70279189-47a4-48f9-9957-8400ed4e92a5 |
| 9 | `p9-big-f120.png` (full detail (1536 x 2048), faithful 120) | 54356fcc-b47a-43a8-9ee6-3283fe3e0d91 |
| 9 | `p9-big-r3-g3.png` (full detail (1536 x 2048), redrawn, seed 3, dial 3) | 874b3295-8acb-4eee-9543-748320c08cb3 |
| 9 | `p9-big-r5-g3.png` (full detail (1536 x 2048), redrawn, seed 5, dial 3) | 8a5312b4-f9fd-4342-905a-18ebca22bdec |
| 9 | `p9-big-r3-g5.png` (full detail (1536 x 2048), redrawn, seed 3, dial 5) | 96bf3dc5-ad9e-4877-a9e4-da61865f0bb1 |
| 9 | `p9-big-r5-g5.png` (full detail (1536 x 2048), redrawn, seed 5, dial 5) | e20aa8d7-6933-454f-a2d8-45e58a16a9a3 |
| 9 | `p9-big-f200-g12.png` (full detail (1536 x 2048), faithful 200, dial 12) | e0417ceb-51f9-4cfb-9b51-6b35b12b5e68 |
| 9 | `p9-pro-keepface.png` (pro flash (6 generations), its own size) | a7a0fc95-3cbf-4da9-b949-d2526b01317b |
| 5 | `p5-cropB-r1.png` (crop B, redrawn, seed 1) | 8bfa6f1f-43c5-4a01-bdcd-4f0e4db71702 |
| 5 | `p5-cropB-r2.png` (crop B, redrawn, seed 2) | 62bde1b8-b4e0-41ad-92aa-1f0c50a23fcc |
| 5 | `p5-cropB-r8.png` (crop B, redrawn, seed 8) | 29199a04-a980-47d7-8037-d70250802000 |
| 5 | `p5-cropB-r17.png` (crop B, redrawn, seed 17) | f35f5f15-3100-4adb-a4b3-59b4e5ca08b1 |
| 5 | `p5-cropB-r23.png` (crop B, redrawn, seed 23) | 4b328159-81d2-4190-bbcd-d88d13980e0f |
| 5 | `p5-cropB-r31.png` (crop B, redrawn, seed 31) | c60dde20-ecd1-4413-bcb6-c05f5edbdd2a |
| 5 | `p5-cropB-r3-g3.png` (crop B, redrawn, seed 3, dial 3) | 83a7162d-2e20-4212-adc1-cbcba8b8f066 |
| 5 | `p5-cropB-r3-g5.png` (crop B, redrawn, seed 3, dial 5) | 9c3e7409-7f3c-4da1-a530-63108c758467 |
