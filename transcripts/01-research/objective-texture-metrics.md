# Objective texture / material metrics

## User / orchestrator

Research task, read-only (do not edit repo files). Use web search and web fetch.

Context: I build 3D game assets procedurally (Blender Python): shared tiling PBR surfaces (albedo/normal/roughness/AO) plus baked wear masks (curvature, AO, cavity) that drive chips, grime and rust in a shader. A vision-LLM judge that compares our renders with professional scan-based CC0 assets (Poly Haven) has proven unreliable. I want judges that DON'T depend on an LLM's taste: measurable quantities that we compare against the professional assets' own texture maps and renders. Examples: texel density (px/m), roughness map variance and histogram, normal map energy per spatial-frequency band, albedo value range (PBR-valid albedo ranges), edge-wear width, and how far each of these sits from the professional distribution.

Find:
1. Industry practice: published texel-density standards, PBR albedo/roughness validation ranges (e.g. Unreal/Unity/Substance PBR guides, the DONTNOD PBR chart, Allegorithmic "PBR Guide" vol 1/2), and how studios QA material quality (any GDC/SIGGRAPH talks on automated material validation).
2. Research on perceptual quality of textures and materials: texture-synthesis evaluation metrics (e.g. SIFID, Gram-matrix / Portilla-Simoncelli texture statistics, LPIPS / DISTS for texture similarity), material appearance perception (Fleming, "Visual perception of materials"), and texture-quality assessment for 3D meshes (e.g. textured mesh quality metrics such as Nehmé et al., Guo et al., the TMQA dataset).
3. Methods for a "degradation ladder" / psychophysical calibration: degrade a good asset's parameters step by step (normal strength, texture resolution, roughness variation, bevel width) and measure where quality detectably drops (just-noticeable difference, 2AFC, psychometric curves). Any paper that uses parameter sweeps on materials to calibrate perception.
4. Procedural material papers that optimize parameters to match a reference (e.g. MATch, "differentiable procedural materials", Hu et al. inverse procedural material modeling, MatFormer, VLMaterial, MatSynth dataset) because these define a measurable "distance to reference material".

Deliver a concise report (≤1000 words): a table (title, authors, year, URL/arXiv ID, one line on why it's useful), then a short list of the 5-8 concrete metrics I could compute on my assets vs the references, each with the source that backs it. Only list sources you actually found; flag anything uncertain.

**tool call:** ToolSearch

```
{
 "query": "select:WebSearch,WebFetch",
 "max_results": 2
}
```

<details><summary>result: ToolSearch</summary>

```

```

</details>

**tool call:** WebSearch

```
{
 "query": "DONTNOD PBR chart albedo values sRGB range Physically Based Rendering",
 "mode": "standard"
}
```

**tool call:** WebSearch

```
{
 "query": "Substance PBR Guide albedo 30-50 sRGB 240 metal reflectance range",
 "mode": "standard"
}
```

**tool call:** WebSearch

```
{
 "query": "Unity material validator albedo luminance range specular PBR validation",
 "mode": "standard"
}
```

**tool call:** WebSearch

```
{
 "query": "texel density standard 512 px/m 1024 px/m game art first person",
 "mode": "standard"
}
```

<details><summary>result: WebSearch</summary>

```
Web search results for query: "DONTNOD PBR chart albedo values sRGB range Physically Based Rendering"

Links: [{"title":"Website powered by","url":"https://shinsoj.artstation.com/blog/Q9j6/pbr-color-space-conversion-and-albedo-chart"},{"title":"Albedo chart","url":"https://blog.csdn.net/cubesky/article/details/106095521"},{"title":"Appendix - Charts Is the Surface Metal? / Reflectance Values /Correct/ Incorrect Comparisons","url":"https://www.adobe.com/learn/substance-3d-designer/web/the-pbr-guide-part-2?ntd=1"},{"title":"Professional Documents","url":"https://www.scribd.com/document/450243605/PBR"},{"title":"TUTORIAL ARTICLEBeginner65 min","url":"https://www.adobe.com/learn/substance-3d-designer/web/the-pbr-guide-part-2"},{"title":"bringing life to legends character art in baldurs gate 3","url":"https://adobe.com/products/substance3d/magazine/bringing-life-to-legends-character-art-in-baldurs-gate-3.html"},{"title":"Dark Dielectric Materials","url":"https://docs-alpha.unity3d.com/cn/2018.1/uploads/ExpertGuides/Dark_Dielectric_Materials.pdf"},{"title":"docs.studio-397.com","url":"https://docs.studio-397.com/x/EgBDAg"},{"title":"Professional Documents","url":"https://www.scribd.com/document/452618278/Dark-Dielectric-Materials-pdf"},{"title":"albedo material vaules chart","url":"https://polycount.com/discussion/215236/albedo-material-vaules-chart"},{"title":"polycount.com","url":"https://polycount.com/discussion/comment/2704912"},{"title":"In Best Practices, Materials & Lighting
... [2199 more characters cut]
```

</details>

<details><summary>result: WebSearch</summary>

```
Web search results for query: "Substance PBR Guide albedo 30-50 sRGB 240 metal reflectance range"

Links: [{"title":"TUTORIAL ARTICLEBeginner65 min","url":"https://www.adobe.com/learn/substance-3d-designer/web/the-pbr-guide-part-2"},{"title":"Appendix - Charts Is the Surface Metal? / Reflectance Values /Correct/ Incorrect Comparisons","url":"https://www.adobe.com/learn/substance-3d-designer/web/the-pbr-guide-part-2?ntd=1"},{"title":"PBR Guide   Wes McDermott, allegorithmic, 2018","url":"https://cgvr.cs.uni-bremen.de/teaching/cg_literatur/PBR Guide - Wes McDermott, allegorithmic, 2018.pdf"},{"title":"Professional Documents","url":"https://www.scribd.com/document/413439897/286277128-PBR-Guide-Vol-2"},{"title":"Professional Documents","url":"https://www.scribd.com/document/450243605/PBR"},{"title":"pbr validate","url":"https://helpx.adobe.com/substance-3d-sampler/filters/tools/pbr-validate.html"},{"title":"Website powered by","url":"https://shinsoj.artstation.com/blog/Q9j6/pbr-color-space-conversion-and-albedo-chart"},{"title":"blog.csdn.net","url":"https://blog.csdn.net/wodownload2/article/details/100546493"},{"title":"Professional Documents","url":"https://www.scribd.com/doc/286276984/PBR-Guide-Vol-1"},{"title":"Professional Documents","url":"https://www.scribd.com/document/426616737/PBR-Guide-Vol-1-pdf"}]

The search turned up partial support for your numbers, but the figures come from different sources and don't all agree.

- **Dark albedo threshold (30–50 sRGB):** A copy of
... [1300 more characters cut]
```

</details>

<details><summary>result: WebSearch</summary>

```
Web search results for query: "Unity material validator albedo luminance range specular PBR validation"

Links: [{"title":"docs.unity3d.com","url":"https://docs.unity3d.com:443/Manual/MaterialValidator.html"},{"title":"material validator validate","url":"https://docs.unity.com/en-us/engine/6000.0/manual/materials-and-shaders/materials/troubleshooting/material-validator-validate"},{"title":"material validator validate","url":"https://docs.unity.com/en-us/engine/6000.6/manual/materials-and-shaders/materials/troubleshooting/material-validator-validate"},{"title":"material validator validate","url":"https://docs.unity.com/en-us/engine/6000.7/manual/materials-and-shaders/materials/troubleshooting/material-validator-validate"},{"title":"Version: 2020.1","url":"https://docs.unity3d.com/2020.1/Documentation/Manual/MaterialValidator.html"},{"title":"Version: 2019.3","url":"https://docs.unity3d.com/ru/2019.3/Manual/MaterialValidator.html"},{"title":"Standard Particle Shaders","url":"https://docs.unity3d.com/ru/2018.3/Manual/MaterialValidator.html"},{"title":"material validator","url":"https://docs.unity.com/en-us/engine/6000.0/manual/materials-and-shaders/materials/troubleshooting/material-validator"},{"title":"Version: 2020.1","url":"https://docs.unity3d.com/es/2020.1/Manual/MaterialValidator.html"},{"title":"material validator","url":"https://docs.unity.com/en-us/engine/6000.3/manual/materials-and-shaders/materials/troubleshooting/material-validator"},{"title":"Version: 2018.4","url"
... [2643 more characters cut]
```

</details>

<details><summary>result: WebSearch</summary>

```
Web search results for query: "texel density standard 512 px/m 1024 px/m game art first person"

Links: [{"title":"Texel Density Standards for AAA First-Person Shooter Games?","url":"https://forums.unrealengine.com/t/texel-density-standards-for-aaa-first-person-shooter-games/1646118"},{"title":"Texel Density","url":"https://learn.foundry.com/modo/content/help/pages/uving/texel_density.html"},{"title":"Texel Density","url":"https://learn.foundry.com/modo/Content/help/pages/uving/texel_density.html"},{"title":"Resolution/Texel Density","url":"https://forums.unrealengine.com/t/resolution-texel-density/387342"},{"title":"habr.com","url":"https://habr.com/post/315146"},{"title":"Texel Density","url":"https://learn.foundry.com/modo/12.0/content/help/pages/uving/texel_density.html"},{"title":"polycount.com","url":"https://polycount.com/discussion/comment/2789065"},{"title":"Textel Density for 2048 texture (for 3rd person game)","url":"https://forums.unrealengine.com/t/textel-density-for-2048-texture-for-3rd-person-game/678150"},{"title":"Hey folks,","url":"https://polycount.com/discussion/comment/2755333"},{"title":"texture resolution guide games 512 1k 2k 4k","url":"https://www.strayspark.studio/blog/texture-resolution-guide-games-512-1k-2k-4k"},{"title":"polycount.com","url":"https://polycount.com/discussion/comment/1740645"},{"title":"Texel Density Basics Every Artist Should Know","url":"https://rebusfarm.net/blog/texel-density-basics-every-artist-should-know"},{"title":"polycoun
... [2041 more characters cut]
```

</details>

**tool call:** WebSearch

```
{
 "query": "SIFID single image FID texture synthesis evaluation SinGAN",
 "mode": "standard"
}
```

**tool call:** WebSearch

```
{
 "query": "DISTS image quality assessment unifying structure and texture similarity Ding 2020 arXiv",
 "mode": "standard"
}
```

**tool call:** WebSearch

```
{
 "query": "Nehmé textured mesh quality assessment dataset TMQA Guo perceptual quality textured meshes",
 "mode": "standard"
}
```

**tool call:** WebSearch

```
{
 "query": "Fleming 2014 \"Visual perception of materials and their properties\" Vision Research",
 "mode": "standard"
}
```

<details><summary>result: WebSearch</summary>

```
Web search results for query: "SIFID single image FID texture synthesis evaluation SinGAN"

Links: [{"title":"Local Padding in Patch-Based GANs for Seamless Infinite-Sized Texture Synthesis","url":"https://arxiv.org/pdf/2309.02340"},{"title":"arxiv.org","url":"https://arxiv.org/pdf/1905.01164"},{"title":"ExSinGAN: Learning an Explainable Generative Model from a Single Image","url":"https://arxiv.org/pdf/2105.07350"},{"title":"Training energy-based models from a single image for internal learning and inference using trained models","url":"https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/12223706"},{"title":"GramGAN: Deep 3D Texture Synthesis From 2D Exemplars","url":"https://arxiv.org/pdf/2006.16112"},{"title":"Learning Spatially-Adaptive Squeeze-Excitation Networks for Image Synthesis and Image Recognition","url":"https://arxiv.org/pdf/2112.14804"},{"title":"PetsGAN: Rethinking Priors for Single Image Generation","url":"https://arxiv.org/pdf/2203.01488"},{"title":"Texturize a GAN Using a Single Image","url":"https://arxiv.org/pdf/2302.10600"},{"title":"Improved Techniques for Training Single-Image GANs","url":"https://arxiv.org/pdf/2003.11512"},{"title":"Diverse Single Image Generation with Controllable Global Structure11footnotemark: 1","url":"https://ar5iv.labs.arxiv.org/html/2102.04780"}]

SIFID is a single-image version of FID, and the results show it is commonly used to score SinGAN-style texture models, though it is an imperfect metric.

- **What it meas
... [1575 more characters cut]
```

</details>

<details><summary>result: WebSearch</summary>

```
Web search results for query: "DISTS image quality assessment unifying structure and texture similarity Ding 2020 arXiv"

Links: [{"title":"arxiv.org","url":"https://arxiv.org/pdf/2004.07728v2"},{"title":"arxiv.org","url":"https://arxiv.org/pdf/2004.07728v3.pdf"},{"title":"Image quality assessment: Unifying structure and texture similarity","url":"https://www.cns.nyu.edu/~lcv/pubs/makeAbs.php?loc=Ding20"},{"title":"arxiv.org","url":"https://arxiv.org/abs/2004.07728"},{"title":"github.com","url":"https://github.com/dingkeyan93/DISTS"},{"title":"image quality assessment unifying structure and texture similarit","url":"https://scholars.cityu.edu.hk/en/publications/image-quality-assessment-unifying-structure-and-texture-similarit/"},{"title":"www.github.com","url":"https://www.github.com/LONG-9621/IQA01"},{"title":"Locally Adaptive Structure and Texture Similarity","url":"https://ar5iv.labs.arxiv.org/html/2110.08521"},{"title":"dists-pytorch 0.1","url":"https://simple-repository.app.cern.ch/project/dists-pytorch"},{"title":"Image Quality Assessment: Unifying Structure and Texture Similarity","url":"https://deepai.org/publication/image-quality-assessment-unifying-structure-and-texture-similarity"}]

The paper is Ding, Ma, Wang, and Simoncelli's "Image Quality Assessment: Unifying Structure and Texture Similarity," arXiv:2004.07728, first submitted in April 2020 and revised through December 2020. It was published in IEEE Trans. Pattern Analysis and Machine Intelligence, vol. 44(5),
... [1104 more characters cut]
```

</details>

<details><summary>result: WebSearch</summary>

```
Web search results for query: "Fleming 2014 "Visual perception of materials and their properties" Vision Research"

Links: [{"title":"Ritchie, JB, Paulun, VC, Storrs, KR, & Fleming, RW; 2021; Material perception for philosophers; PHILOSOPHY COMPASS","url":"https://www.mit.edu/~vpaulun/papers/Ritchie, JB, Paulun, VC, Storrs, KR, & Fleming, RW; 2021; Material perception for philosophers; PHILOSOPHY COMPASS.pdf"},{"title":"pmc.ncbi.nlm.nih.gov","url":"https://pmc.ncbi.nlm.nih.gov/articles/PMC4132332"},{"title":"can you see what you feel","url":"https://persci.mit.edu/pub_pdfs/can-you-see-what-you-feel.pdf"},{"title":"sharanetal14 JoV","url":"https://people.csail.mit.edu/lavanya/PDF/sharanetal14_JoV.pdf"},{"title":"pmc.ncbi.nlm.nih.gov","url":"https://pmc.ncbi.nlm.nih.gov/articles/PMC6919301"},{"title":"Roland William Fleming","url":"https://en.wikipedia.org/wiki/Roland_William_Fleming"},{"title":"pmc.ncbi.nlm.nih.gov","url":"https://pmc.ncbi.nlm.nih.gov/articles/PMC4523161"},{"title":"www.biorxiv.org","url":"https://www.biorxiv.org/content/10.1101/2019.12.31.892083v1.full.pdf"},{"title":"pmc.ncbi.nlm.nih.gov","url":"https://pmc.ncbi.nlm.nih.gov/articles/PMC3699883"},{"title":"Human Visual Perception and Classification of Materials","url":"https://gepris.dfg.de/gepris/projekt/17978389/ergebnisse"}]

The search didn't return the Vision Research article itself, so I can't confirm its abstract or full citation. The results do show that it's a widely cited review that other papers po
... [1476 more characters cut]
```

</details>

<details><summary>result: WebSearch</summary>

```
Web search results for query: "Nehmé textured mesh quality assessment dataset TMQA Guo perceptual quality textured meshes"

Links: [{"title":"TOG 2023","url":"https://perso.liris.cnrs.fr/guillaume.lavoue/revue/TOG_2023.pdf"},{"title":"Textured Mesh Quality Assessment dataset - version1","url":"https://datasets.liris.cnrs.fr/node/61"},{"title":"TOG 2023 supp","url":"https://perso.liris.cnrs.fr/guillaume.lavoue/revue/TOG_2023_supp.pdf"},{"title":"Textured Mesh Quality Assessment dataset - version1","url":"https://datasets.liris.cnrs.fr/textured-mesh-quality-assessment-dataset-version1"},{"title":"Textured Mesh Quality Assessment: Large-Scale Dataset and Deep Learning-based Quality Metric","url":"https://arxiv.org/pdf/2202.02397"},{"title":"SJTU-TMQA: A quality assessment database for static mesh with texture map","url":"https://arxiv.org/pdf/2309.15675"},{"title":"arxiv.org","url":"https://arxiv.org/pdf/2309.15675v1"},{"title":"SJTU-TMQA: A quality assessment database for static mesh with texture map","url":"https://ar5iv.labs.arxiv.org/html/2309.15675"},{"title":"arxiv.org","url":"https://arxiv.org/abs/2309.15675v1"},{"title":"HybridMQA: Exploring Geometry-Texture Interactions for Colored Mesh Quality Assessment","url":"https://arxiv.org/pdf/2412.01986"}]

The Nehmé et al. dataset is the main public resource for this topic. It was published with a 2023 ACM TOG paper and is also on arXiv (2202.02397).

- **Scale:** More than 343k distorted meshes generated from the compression 
... [1304 more characters cut]
```

</details>

**tool call:** WebSearch

```
{
 "query": "Fleming \"Visual perception of materials and their properties\" Vision Research 94 2014 62-75",
 "mode": "standard"
}
```

**tool call:** WebSearch

```
{
 "query": "MATch differentiable material graphs procedural material capture Shi 2020 arXiv",
 "mode": "standard"
}
```

**tool call:** WebSearch

```
{
 "query": "MatSynth dataset Vecchio CVPR 2024 arXiv; VLMaterial procedural material generation vision-language",
 "mode": "standard"
}
```

**tool call:** WebSearch

```
{
 "query": "Hu inverse procedural material modeling 2022 \"node graph\" arXiv; MatFormer Guerrero procedural material transformer",
 "mode": "standard"
}
```

<details><summary>result: WebSearch</summary>

```
Web search results for query: "Fleming "Visual perception of materials and their properties" Vision Research 94 2014 62-75"

Links: [{"title":"Ritchie, JB, Paulun, VC, Storrs, KR, & Fleming, RW; 2021; Material perception for philosophers; PHILOSOPHY COMPASS","url":"https://www.mit.edu/~vpaulun/papers/Ritchie, JB, Paulun, VC, Storrs, KR, & Fleming, RW; 2021; Material perception for philosophers; PHILOSOPHY COMPASS.pdf"},{"title":"pmc.ncbi.nlm.nih.gov","url":"https://pmc.ncbi.nlm.nih.gov/articles/PMC4132332"},{"title":"sharanetal14 JoV","url":"https://people.csail.mit.edu/lavanya/PDF/sharanetal14_JoV.pdf"},{"title":"can you see what you feel","url":"https://persci.mit.edu/pub_pdfs/can-you-see-what-you-feel.pdf"},{"title":"pmc.ncbi.nlm.nih.gov","url":"https://pmc.ncbi.nlm.nih.gov/articles/PMC6919301"},{"title":"pmc.ncbi.nlm.nih.gov","url":"https://pmc.ncbi.nlm.nih.gov/articles/PMC4523161"},{"title":"Roland William Fleming","url":"https://en.wikipedia.org/wiki/Roland_William_Fleming"},{"title":"www.biorxiv.org","url":"https://www.biorxiv.org/content/10.1101/2019.12.31.892083v1.full.pdf"},{"title":"pmc.ncbi.nlm.nih.gov","url":"https://pmc.ncbi.nlm.nih.gov/articles/PMC3699883"},{"title":"Human Visual Perception and Classification of Materials","url":"https://gepris.dfg.de/gepris/projekt/17978389/ergebnisse"}]

I couldn't find the Vision Research paper itself in these results, so I can't confirm its abstract, DOI, or full text. The results do show that other researchers cite it as a
... [1297 more characters cut]
```

</details>

<details><summary>result: WebSearch</summary>

```
Web search results for query: "MATch differentiable material graphs procedural material capture Shi 2020 arXiv"

Links: [{"title":"Match: differentiable material graphs for procedural material capture","url":"https://dspace.mit.edu/entities/publication/c1487622-b0ae-4002-9a59-4f26c9388494"},{"title":"cdfg.mit.edu","url":"https://cdfg.mit.edu/assets/files/match.pdf"},{"title":"Match: differentiable material graphs for procedural material capture","url":"https://dspace.mit.edu/handle/1721.1/134067"},{"title":"dc.contributor.author | Shi, Liang | |","url":"https://dspace.mit.edu/handle/1721.1/134067?show=full"},{"title":"cdfg.csail.mit.edu","url":"https://cdfg.csail.mit.edu/assets/files/match.pdf"},{"title":"research.adobe.com","url":"https://research.adobe.com/publication/match/"},{"title":"cfg.mit.edu","url":"https://cfg.mit.edu/publications/match"},{"title":"ToG20 S","url":"https://people.csail.mit.edu/liangs/papers/ToG20_S.pdf"},{"title":"cdfg.csail.mit.edu","url":"https://cdfg.csail.mit.edu/publications/match"},{"title":"MATch: Differentiable Material Graphs for","url":"https://match.csail.mit.edu/"}]

The paper is "MATch: Differentiable Material Graphs for Procedural Material Capture" by Liang Shi, Beichen Li, Miloš Hašan, Kalyan Sunkavalli, Tamy Boubekeur, Radomír Měch, and Wojciech Matusik. It was published in ACM Transactions on Graphics in 2020 for SIGGRAPH Asia. I didn't find an arXiv listing in these results, so the published ACM version is the one to cite.

- **Core
... [1339 more characters cut]
```

</details>

<details><summary>result: WebSearch</summary>

```
Web search results for query: "MatSynth dataset Vecchio CVPR 2024 arXiv; VLMaterial procedural material generation vision-language"

Links: [{"title":"VLMaterial: Procedural Material Generation with Large Vision-Language Models","url":"https://arxiv.org/html/2501.18623v2"},{"title":"VLMaterial: Procedural Material Generation with Large Vision-Language Models","url":"https://ar5iv.labs.arxiv.org/html/2501.18623"},{"title":"iclr.cc","url":"https://iclr.cc/virtual/2025/poster/27856"},{"title":"arxiv.org","url":"https://pdf.arxiv.org/pdf/2501.18623"},{"title":"VLMaterial: Procedural Material Generation with Large Vision-Language Models","url":"https://proceedings.iclr.cc/paper_files/paper/2025/hash/5393eaf0b723278738788520ec54e4b4-Abstract-Conference.html"},{"title":"VLMaterial: Procedural Material Generation with Large Vision-Language Models","url":"https://arxiv.org/pdf/2501.18623"},{"title":"close this message","url":"https://arxiv.org/abs/2501.18623v2"},{"title":"MultiMat: Multimodal Program Synthesis for Procedural Materials using Large Multimodal Models","url":"https://arxiv.org/pdf/2509.22151"},{"title":"arxiv.org","url":"https://arxiv.org/html/2509.22151v2"},{"title":"MultiMat: Multimodal Program Synthesis for Procedural Materials using Large Multimodal Models","url":"https://arxiv.org/html/2509.22151v1"}]

The search returned solid results on VLMaterial but nothing on MatSynth or a CVPR 2024 paper by Vecchio.

**VLMaterial:** It is a paper by Beichen Li, Rundi Wu, and co
... [1135 more characters cut]
```

</details>

<details><summary>result: WebSearch</summary>

```
Web search results for query: "Hu inverse procedural material modeling 2022 "node graph" arXiv; MatFormer Guerrero procedural material transformer"

Links: [{"title":"par.nsf.gov","url":"https://par.nsf.gov/servlets/purl/10356278"},{"title":"ipmm preprint","url":"https://graphics.cs.yale.edu/sites/default/files/ipmm_preprint.pdf"},{"title":"arxiv.org","url":"https://arxiv.org/abs/2109.06395v2"},{"title":"par.nsf.gov","url":"https://par.nsf.gov/servlets/purl/10485688"},{"title":"inverse procedural texture modeling high res 0","url":"https://graphics.cs.yale.edu/sites/default/files/inverse_procedural_texture_modeling_high-res_0.pdf"},{"title":"arxiv.org","url":"https://arxiv.org/abs/2109.06395v1"},{"title":"li beichen 2025","url":"https://cdfg.csail.mit.edu/pdf/theses/phd/li-beichen-2025.pdf"},{"title":"node graph optimization using differentiable proxies","url":"https://graphics.cs.yale.edu/sites/default/files/node_graph_optimization_using_differentiable_proxies.pdf"},{"title":"“A novel framework for inverse procedural texture modeling” by Hu, Dorsey and Rushmeier – ACM SIGGRAPH HISTORY ARCHIVES","url":"https://history.siggraph.org/?p=213159"},{"title":"Generating Procedural Materials from Text or Image Prompts","url":"https://arxiv.org/pdf/2304.13172"}]

I ran one search. It found the 2022 node graph paper and related Hu work, but nothing on MatFormer.

- **Node graph paper (2022):** The SIGGRAPH '22 paper "Node Graph Optimization Using Differentiable Proxies" lists Yiwei Hu,
... [1542 more characters cut]
```

</details>

**tool call:** WebSearch

```
{
 "query": "MatFormer: A Generative Model for Procedural Materials Guerrero Hasan Sunkavalli arXiv 2207.01044",
 "mode": "standard"
}
```

**tool call:** WebSearch

```
{
 "query": "MatSynth: A Modern PBR Materials Dataset arXiv 2401.06056",
 "mode": "standard"
}
```

**tool call:** WebSearch

```
{
 "query": "psychophysics material perception parameter sweep just noticeable difference BRDF roughness gloss perceptual scale Pellacini Wills",
 "mode": "standard"
}
```

**tool call:** WebSearch

```
{
 "query": "texture resolution reduction perceptual threshold psychophysics normal map visibility study rendering level of detail JND",
 "mode": "standard"
}
```

<details><summary>result: WebSearch</summary>

```
Web search results for query: "MatFormer: A Generative Model for Procedural Materials Guerrero Hasan Sunkavalli arXiv 2207.01044"

Links: [{"title":"arxiv.org","url":"https://arxiv.org/pdf/2207.01044"},{"title":"MatFormer: A Generative Model for Procedural Materials","url":"https://ar5iv.labs.arxiv.org/html/2207.01044"},{"title":"We gratefully acknowledge support from","url":"https://export.arxiv.org/abs/2207.01044"},{"title":"research.adobe.com","url":"https://research.adobe.com/publication/matformer"},{"title":"matformer a generative model for procedural materials","url":"https://researchportal.ip-paris.fr/en/publications/matformer-a-generative-model-for-procedural-materials/"},{"title":"“MatFormer: a generative model for procedural materials” by Guerrero, Hasan, Sunkavalli, Mech, Boubekeur, et al. …","url":"https://history.siggraph.org/learning/matformer-a-generative-model-for-procedural-materials-by-guerrero-hasan-sunkavalli-mech-boubekeur-et-al/"},{"title":"“MatFormer: a generative model for procedural materials” by Guerrero, Hasan, Sunkavalli, Mech, Boubekeur, et al. …","url":"https://history.siggraph.org/?p=117820"},{"title":"- 【Updated on May 12, 2025】 Integration of CiNii Dissertations and CiNii Books into CiNii Research","url":"https://cir.nii.ac.jp/crid/1360865817587138944?lang=en"},{"title":"api.crossref.org","url":"https://api.crossref.org/works/10.1145%2F3528223.3530173"},{"title":"Generating Procedural Materials from Text or Image Prompts","url":"https://arxiv.
... [1298 more characters cut]
```

</details>

<details><summary>result: WebSearch</summary>

```
Web search results for query: "MatSynth: A Modern PBR Materials Dataset arXiv 2401.06056"

Links: [{"title":"Computer Science > Computer Vision and Pattern Recognition","url":"https://arxiv.org/abs/2401.06056"},{"title":"MatSynth: A Modern PBR Materials Dataset","url":"https://arxiv.org/pdf/2401.06056"},{"title":"MatSynth: A Modern PBR Materials Dataset","url":"https://arxiv.org/html/2401.06056v3"},{"title":"arxiv.org","url":"https://arxiv.org/html/2401.06056v1"},{"title":"close this message","url":"https://arxiv.org/abs/2401.06056v3"},{"title":"arxiv.org","url":"https://arxiv.org/pdf/2401.06056v3.pdf"},{"title":"matsynth a modern pbr materials dataset","url":"https://research.adobe.com/publication/matsynth-a-modern-pbr-materials-dataset"},{"title":"astro.paperswithcode.com","url":"https://astro.paperswithcode.com/dataset/matsynth"},{"title":"MatSynth: A Modern PBR Materials Dataset","url":"https://astro.paperswithcode.com/paper/matsynth-a-modern-pbr-materials-dataset"},{"title":"MatSynth: A Modern PBR Materials Dataset","url":"https://openaccess.thecvf.com/content/CVPR2024/html/Vecchio_MatSynth_A_Modern_PBR_Materials_Dataset_CVPR_2024_paper.html"}]

The arXiv paper 2401.06056 is "MatSynth: A Modern PBR Materials Dataset" by Giuseppe Vecchio and Valentin Deschaintre. It was first submitted on 11 January 2024 and revised through v3 on 28 May 2024. It was published at CVPR 2024.

- **Contents:** The paper's abstract describes a set of 4,000+ CC0, ultra-high-resolution PBR mater
... [1191 more characters cut]
```

</details>

<details><summary>result: WebSearch</summary>

```
Web search results for query: "texture resolution reduction perceptual threshold psychophysics normal map visibility study rendering level of detail JND"

Links: [{"title":"projet.liris.cnrs.fr","url":"https://projet.liris.cnrs.fr/pisco/wp-content/uploads/2018/03/TVCG2018.pdf"},{"title":"VisTexRes: Visibility thresholds for Texture Resolution","url":"https://www.repository.cam.ac.uk/handle/1810/296456"},{"title":"www.pdf.inf.usi.ch","url":"https://www.pdf.inf.usi.ch/papers/TextureResolution.pdf"},{"title":"escholarship.org","url":"https://escholarship.org/content/qt9w80j8xj/qt9w80j8xj.pdf"},{"title":"Selecting texture resolution","url":"https://texture-metrics.mpi-inf.mpg.de/"},{"title":"en-cg-web.coecis.cornell.edu","url":"https://en-cg-web.coecis.cornell.edu/pubs/2002/WPG02.pdf"},{"title":"w1.graphics.cornell.edu","url":"https://w1.graphics.cornell.edu/pubs/2002/WPG02.pdf"},{"title":"Just noticeable difference survey of computer generated imagery using normal maps","url":"https://docs.lib.purdue.edu/dissertations/AAI1565037"},{"title":"Selecting texture resolution using a task-specific visibility metric","url":"https://www.repository.cam.ac.uk/handle/1810/296490"},{"title":"docs.lib.purdue.edu","url":"https://docs.lib.purdue.edu/open_access_theses/191"}]

The search turned up several relevant studies, though none directly measures a JND for normal-map-based texture resolution reduction.

- **Closest match for mesh LOD JND:** A 2014 Purdue master's thesis by Hoerter reports 
... [2150 more characters cut]
```

</details>

<details><summary>result: WebSearch</summary>

```
Web search results for query: "psychophysics material perception parameter sweep just noticeable difference BRDF roughness gloss perceptual scale Pellacini Wills"

Links: [{"title":"jlupub.ub.uni-giessen.de","url":"https://jlupub.ub.uni-giessen.de/bitstreams/3b203030-018d-4791-991d-e327d2653445/download"},{"title":"w1.graphics.cornell.edu","url":"https://w1.graphics.cornell.edu/pubs/2001/FPG01.pdf"},{"title":"en-cg-web.coecis.cornell.edu","url":"https://en-cg-web.coecis.cornell.edu/pubs/2001/FPG01.pdf"},{"title":"lirias.kuleuven.be","url":"https://lirias.kuleuven.be/retrieve/5394"},{"title":"pmc.ncbi.nlm.nih.gov","url":"https://pmc.ncbi.nlm.nih.gov/articles/PMC8340650"},{"title":"s41598 021 95416 6","url":"https://www.nature.com/articles/s41598-021-95416-6.pdf"},{"title":"pmc.ncbi.nlm.nih.gov","url":"https://pmc.ncbi.nlm.nih.gov/articles/PMC8361131"},{"title":"washington.edu","url":"https://www.cs.washington.edu/homes/sagarwal/perceptual.pdf"},{"title":"homes.cs.washington.edu","url":"https://homes.cs.washington.edu/~sagarwal/perceptual.pdf"},{"title":"Material Fingerprinting: Identifying and Predicting Perceptual Attributes of Material Appearance","url":"https://arxiv.org/pdf/2410.13615"}]

The search turned up the core Pellacini-related work and a few related studies, but no single paper that is a roughness-specific JND sweep.

- **Ferwerda, Pellacini & Greenberg (2001)** introduced a psychophysically based gloss model that studies the multidimensional nature of gloss perce
... [1668 more characters cut]
```

</details>

**tool call:** WebSearch

```
{
 "query": "Guo Vidal Cheng Dupont Lavoué subjective and objective visual quality assessment of textured 3D meshes ACM TAP 2016",
 "mode": "standard"
}
```

**tool call:** WebFetch

```
Give title, authors, year, venue, and main findings: which maps were degraded (diffuse, normal, roughness?), how, what psychophysical method, and which metrics predicted perception.
```

**tool call:** WebSearch

```
{
 "query": "Lagarde \"Moving Frostbite to Physically Based Rendering\" validation albedo luminance range debug view",
 "mode": "standard"
}
```

<details><summary>result: WebFetch</summary>

```
REDIRECT DETECTED: The URL redirects to a location that was not fetched automatically.

    Original URL: https://projet.liris.cnrs.fr/pisco/wp-content/uploads/2018/03/TVCG2018.pdf
    Redirect URL (from the server's Location header — server-supplied, not verified): https://pisco.projet.liris.cnrs.fr/wp-content/uploads/2018/03/TVCG2018.pdf
    Status: 301 Moved Permanently

    To complete your request, I need to fetch content from the redirected URL. Please use WebFetch again with these parameters:
    - url: "https://pisco.projet.liris.cnrs.fr/wp-content/uploads/2018/03/TVCG2018.pdf"
    - prompt: "Give title, authors, year, venue, and main findings: which maps were degraded (diffuse, normal, roughness?), how, what psychophysical method, and which metrics predicted perception."
```

</details>

**tool call:** WebSearch

```
{
 "query": "Portilla Simoncelli 2000 parametric texture model joint statistics complex wavelet IJCV; Gatys texture synthesis Gram matrix 2015",
 "mode": "standard"
}
```

<details><summary>result: WebSearch</summary>

```
Web search results for query: "Guo Vidal Cheng Dupont Lavoué subjective and objective visual quality assessment of textured 3D meshes ACM TAP 2016"

Links: [{"title":"arxiv.org","url":"https://arxiv.org/pdf/2102.03982.pdf"},{"title":"arxiv.org","url":"https://arxiv.org/abs/2102.03982v1"},{"title":"theses.fr","url":"https://theses.fr/2016LYSEI099/abes"},{"title":"TAP2016 supp","url":"https://perso.liris.cnrs.fr/guillaume.lavoue/revue/TAP2016-supp.pdf"},{"title":"Subjective and Objective Visual Quality Assessment of Textured 3D Meshes","url":"https://astro.paperswithcode.com/paper/subjective-and-objective-visual-quality"},{"title":"api.crossref.org","url":"https://api.crossref.org/works/10.1145%2F2996296"},{"title":"Thesis of Jinjiang Guo","url":"https://liris.cnrs.fr/en/node/9140"},{"title":"Subjective and Objective Visual Quality Assessment of Textured 3D Meshes","url":"https://arxiv.org/pdf/2102.03982"},{"title":"Guillaume Lavoué Homepage","url":"https://perso.liris.cnrs.fr/guillaume.lavoue/data/datasets.html"},{"title":"TOG 2023","url":"https://perso.liris.cnrs.fr/guillaume.lavoue/revue/TOG_2023.pdf"}]

The paper exists and matches the core of your query, but the author list differs. The ACM reference lists Jinjiang Guo, Vincent Vidal, Irene Cheng, Anup Basu, Atilla Baskurt, and Guillaume Lavoué, so Dupont does not appear as an author. The title is "Subjective and objective visual quality assessment of textured 3D meshes", published in ACM Trans. Appl. Percept. 14, 2, Artic
... [939 more characters cut]
```

</details>

<details><summary>result: WebSearch</summary>

```
Web search results for query: "Lagarde "Moving Frostbite to Physically Based Rendering" validation albedo luminance range debug view"

Links: [{"title":"# Moving Frostbite to Physically Based Rendering 3.0","url":"https://cgvr.informatik.uni-bremen.de/teaching/cg_literatur/Moving Frostbite to Physically Based Rendering 3.0, 2014, Sebastien Lagarde.pdf"},{"title":"moving frostbite to physically based rendering","url":"https://de.slideshare.net/DICEStudio/moving-frostbite-to-physically-based-rendering"},{"title":"s2014 pbs frostbite slides","url":"https://blog.selfshadow.com/publications/s2014-shading-course/frostbite/s2014_pbs_frostbite_slides.pdf"},{"title":"Moving to PBR","url":"https://www.slideshare.net/slideshow/moving-frostbite-to-physically-based-rendering/41070721"},{"title":"moving frostbite to pb","url":"https://ea.com/frostbite/news/moving-frostbite-to-pb"},{"title":"moving frostbite to pb","url":"https://careers.ea.com/frostbite/news/moving-frostbite-to-pb"},{"title":"google.github.io","url":"https://google.github.io/filament/main/filament.html"},{"title":"google.github.io","url":"https://google.github.io/filament/Filament.html"},{"title":"moving frostbite to pb","url":"https://www.frostbite.com/frostbite/news/moving-frostbite-to-pb"},{"title":"www.slideshare.net","url":"https://www.slideshare.net/slideshow/high-dynamic-range-color-grading-and-display-in-frostbite/72997674"},{"title":"google.github.io","url":"https://google.github.io/filament/Filament.md.html"},{"t
... [2665 more characters cut]
```

</details>

<details><summary>result: WebSearch</summary>

```
Web search results for query: "Portilla Simoncelli 2000 parametric texture model joint statistics complex wavelet IJCV; Gatys texture synthesis Gram matrix 2015"

Links: [{"title":"portilla99 reprint","url":"https://www.cns.nyu.edu/pub/eero/portilla99-reprint.pdf"},{"title":"www.cns.nyu.edu","url":"https://www.cns.nyu.edu/pub/eero/portilla99.pdf"},{"title":"a5e00132373a7031000fd987a3c9f87b Paper","url":"https://proceedings.neurips.cc/paper_files/paper/2015/file/a5e00132373a7031000fd987a3c9f87b-Paper.pdf"},{"title":"pdf.arxiv.org","url":"https://pdf.arxiv.org/pdf/2203.07902"},{"title":"Texture synthesis via projection onto multiscale, multilayer statistics","url":"https://arxiv.org/pdf/2105.10825"},{"title":"A Parametric Texture Model based on Joint Statistics of Complex Wavelet Coefficients","url":"https://www.cns.nyu.edu/~eero/ABSTRACTS/portilla99-abstract.html"},{"title":"a5e00132373a7031000fd987a3c9f87b Paper","url":"https://proceedings.nips.cc/paper_files/paper/2015/file/a5e00132373a7031000fd987a3c9f87b-Paper.pdf"},{"title":"2015/06/16 v0.5.1 IPOL article class","url":"https://www.ipol.im/pub/art/2021/324/article.pdf"},{"title":"Generalized Rectifier Wavelet Covariance Models For Texture Synthesis","url":"https://arxiv.org/pdf/2203.07902"},{"title":"nyu.edu","url":"https://www.cns.nyu.edu/pub/eero/simoncelli98b.pdf"}]

The search turned up the original papers for both models, plus later work comparing them.

**Portilla & Simoncelli (IJCV 2000):** The paper, "A Parametric 
... [1751 more characters cut]
```

</details>

**tool call:** WebFetch

```
Give title, authors, year, venue, and main findings: which maps were degraded (diffuse, normal, gloss?), how, what psychophysical method, and which metrics predicted perception.
```

**tool call:** WebSearch

```
{
 "query": "LPIPS unreasonable effectiveness of deep features as a perceptual metric Zhang 2018 arXiv 1801.03924",
 "mode": "standard"
}
```

<details><summary>result: WebFetch</summary>

```
The server returned HTTP 404 Not Found.

The response body was not retrieved. If this URL requires authentication, use an authenticated tool (e.g. `gh` for GitHub, or an MCP-provided fetch tool) instead of WebFetch.
```

</details>

**tool call:** WebSearch

```
{
 "query": "GDC talk automated asset validation texel density material QA pipeline technical art",
 "mode": "standard"
}
```

**tool call:** WebSearch

```
{
 "query": "Substance 3D Designer PBR Validate node albedo range metallic check",
 "mode": "standard"
}
```

<details><summary>result: WebSearch</summary>

```
Web search results for query: "LPIPS unreasonable effectiveness of deep features as a perceptual metric Zhang 2018 arXiv 1801.03924"

Links: [{"title":"arxiv.org","url":"https://arxiv.org/abs/1801.03924"},{"title":"arxiv.org","url":"https://arxiv.org/abs/1801.03924v1"},{"title":"arxiv.org","url":"https://arxiv.org/pdf/1801.03924.pdf"},{"title":"The Unreasonable Effectiveness of Deep Features as a Perceptual Metric","url":"https://ar5iv.labs.arxiv.org/html/1801.03924"},{"title":"The Unreasonable Effectiveness of Deep Features as a Perceptual Metric","url":"https://arxiv.org/pdf/1801.03924"},{"title":"the unreasonable effectiveness of deep features as a perceptual m","url":"https://experts.illinois.edu/en/publications/the-unreasonable-effectiveness-of-deep-features-as-a-perceptual-m/"},{"title":"huggingface.co","url":"https://huggingface.co/papers/1801.03924"},{"title":"The Unreasonable Effectiveness of Deep Features as a Perceptual Metric","url":"https://richzhang.github.io/PerceptualSimilarity"},{"title":"poster cvpr","url":"https://richzhang.github.io/PerceptualSimilarity/index_files/poster_cvpr.pdf"},{"title":"Zhang The Unreasonable Effectiveness CVPR 2018 paper","url":"https://openaccess.thecvf.com/content_cvpr_2018/papers/Zhang_The_Unreasonable_Effectiveness_CVPR_2018_paper.pdf"}]

The paper is arXiv:1801.03924, "The Unreasonable Effectiveness of Deep Features as a Perceptual Metric," by Richard Zhang, Phillip Isola, Alexei A. Efros, Eli Shechtman, and Oliver Wang. It was
... [1395 more characters cut]
```

</details>

<details><summary>result: WebSearch</summary>

```
Web search results for query: "Substance 3D Designer PBR Validate node albedo range metallic check"

Links: [{"title":"pbr validate","url":"https://helpx.adobe.com/substance-3d-sampler/filters/tools/pbr-validate.html"},{"title":"PBR Validate","url":"https://experienceleague.adobe.com/en/docs/substance-3d-painter/using/effects/filters/advanced-filters/pbr-validate"},{"title":"PBR Validate","url":"https://experienceleague.adobe.com/en/docs/substance-3d-sampler/using/filters/tools/pbr-validate"},{"title":"community.adobe.com","url":"https://community.adobe.com/t5/substance-3d-designer-discussions/checking-pbr-base-color-more-accurately/td-p/12375228"},{"title":"community.adobe.com","url":"https://community.adobe.com/t5/substance-3d-designer-discussions/a-quick-question-about-the-pbr-validation-node/m-p/13825384"},{"title":"checking pbr base color more accurately 626541","url":"https://community.adobe.com/questions-50/checking-pbr-base-color-more-accurately-626541"},{"title":"pbr validate node s albedo to grayscale conversion weights 625632","url":"https://community.adobe.com/questions-50/pbr-validate-node-s-albedo-to-grayscale-conversion-weights-625632"},{"title":"# Material Validator window reference for the Built-In Render Pipeline","url":"https://docs.unity.com/en-us/engine/6000.3/manual/materials-and-shaders/materials/troubleshooting/material-validator.md"},{"title":"Version: Unity 6.2 (6000.2)","url":"https://docs.unity3d.com/6000.2/Documentation/Manual/MaterialValidator.ht
... [2524 more characters cut]
```

</details>

<details><summary>result: WebSearch</summary>

```
Web search results for query: "GDC talk automated asset validation texel density material QA pipeline technical art"

Links: [{"title":"ea98a2b6 8880 4ce0 96c9 eb83bc4dbe9d","url":"https://www.fab.com/listings/ea98a2b6-8880-4ce0-96c9-eb83bc4dbe9d"},{"title":"how do we solve the challenges of gltf asset creation bof","url":"https://www.khronos.org/developers/linkto/how-do-we-solve-the-challenges-of-gltf-asset-creation-bof"},{"title":"how do we solve the challenges of gltf asset creation","url":"https://www.khronos.org/developers/linkto/how-do-we-solve-the-challenges-of-gltf-asset-creation"},{"title":"seed gdc2025 texturesets revolutionizing texture pipelines","url":"https://media.contentapi.ea.com/content/dam/ea/seed/presentations/seed-gdc2025-texturesets-revolutionizing-texture-pipelines.pdf"},{"title":"Game Development 14 min read","url":"https://www.besthub.dev/articles/texture-density-checking-and-art-asset-qa-in-game-development-a-case-study-and-practical-solutions-adcf76684848"},{"title":"SvitchMark - Texel Density Validator","url":"https://forums.unrealengine.com/t/svitchmark-texel-density-validator/2841880"},{"title":"Cover Image for GDC Talk: Smooth Sailing: Using Asset Health Metrics to Optimize 'Voyagers of Nera'","url":"https://luma.com/sh6ue5cu"},{"title":"How I Evaluate 3D Texture Quality Automatically: A Practitioner's Guide","url":"https://www.tripo3d.ai/blog/explore/evaluating-texture-quality-metrics-automatically"},{"title":"2018 Talks Bengio A Holistic Appro
... [2175 more characters cut]
```

</details>

**tool call:** WebSearch

```
{
 "query": "Lavoué 2018 TVCG psychophysical texture compression diffuse normal map masking \"textured 3D\" perceived quality study",
 "mode": "standard"
}
```

**tool call:** WebSearch

```
{
 "query": "Ramanarayanan Ferwerda Walter Bala \"Visual equivalence\" 2007 SIGGRAPH",
 "mode": "standard"
}
```

**tool call:** WebSearch

```
{
 "query": "Khronos 3D Commerce asset creation guidelines texel density PBR safe colors validator github",
 "mode": "standard"
}
```

**tool call:** WebSearch

```
{
 "query": "Lagarde blog \"feeding a physically based shading model\" DONTNOD chart seblagarde",
 "mode": "standard"
}
```

<details><summary>result: WebSearch</summary>

```
Web search results for query: "Ramanarayanan Ferwerda Walter Bala "Visual equivalence" 2007 SIGGRAPH"

Links: [{"title":"Visual Equivalence: Towards a New Standard for Image Fidelity","url":"https://www.cs.cornell.edu/~kb/projects/VEP"},{"title":"www.cs.cornell.edu","url":"https://www.cs.cornell.edu/~kb/bib/VEPSIG07Bib.txt"},{"title":"history.siggraph.org","url":"https://history.siggraph.org/?p=115385"},{"title":"SIGGRAPH 2007: Technical Papers","url":"https://history.siggraph.org/learning-overview/siggraph-2007-technical-papers/}"},{"title":"api.crossref.org","url":"https://api.crossref.org/works/10.1145%2F1276377.1276472"},{"title":"Back to articles","url":"https://library.imaging.org/cic/articles/16/1/art00066"},{"title":"puma.ub.uni-stuttgart.de","url":"https://puma.ub.uni-stuttgart.de/bibtex/171f0573335e91f8bc7d767011b71b52d"},{"title":"www.cs.cornell.edu","url":"https://www.cs.cornell.edu/~kb/bib/VECIC08Bib.txt"},{"title":"springerprofessional.de","url":"https://www.springerprofessional.de/doi/10.1145/1276377.1276472"},{"title":"cs.cornell.edu","url":"https://cs.cornell.edu/~kb/publications/SIG10VPLperception.pdf"}]

The paper is "Visual Equivalence: Towards a New Standard for Image Fidelity" (SIGGRAPH 2007, published in ACM Transactions on Graphics vol. 26, no. 3), by Ganesh Ramanarayanan, James Ferwerda, Bruce Walter, and Kavita Bala. The sources I found agree on the basic facts, though their listed page numbers and author orders vary slightly.

- **Core idea:** The a
... [1118 more characters cut]
```

</details>

<details><summary>result: WebSearch</summary>

```
Web search results for query: "Lavoué 2018 TVCG psychophysical texture compression diffuse normal map masking "textured 3D" perceived quality study"

Links: [{"title":"Textured Mesh Quality Assessment: Large-Scale Dataset and Deep Learning-based Quality Metric","url":"https://arxiv.org/pdf/2202.02397"},{"title":"arxiv.org","url":"https://arxiv.org/pdf/2102.03982.pdf"},{"title":"TOG 2023","url":"https://perso.liris.cnrs.fr/guillaume.lavoue/revue/TOG_2023.pdf"},{"title":"Subjective and Objective Visual Quality Assessment of Textured 3D Meshes","url":"https://arxiv.org/pdf/2102.03982"},{"title":"api.crossref.org","url":"https://api.crossref.org/works/10.1145%2F2996296"},{"title":"cnrs.fr","url":"https://perso.liris.cnrs.fr/guillaume.lavoue/revue/TVCG2015.pdf"},{"title":"TOG 2023 supp","url":"https://perso.liris.cnrs.fr/guillaume.lavoue/revue/TOG_2023_supp.pdf"},{"title":"arxiv.org","url":"https://arxiv.org/abs/2102.03982v1"},{"title":"projet.liris.cnrs.fr","url":"https://projet.liris.cnrs.fr/pisco/wp-content/uploads/2018/03/TVCG2018.pdf"},{"title":"Subjective and Objective Visual Quality Assessment of Textured 3D Meshes","url":"https://astro.paperswithcode.com/paper/subjective-and-objective-visual-quality"}]

The search didn't return the 2018 TVCG paper's abstract or title, so I can only confirm part of your description.

- **Likely match:** A TVCG 2018 PDF hosted on the LIRIS PISCO project site covers texture compression. It describes a study of how visible compression artifact
... [1244 more characters cut]
```

</details>

<details><summary>result: WebSearch</summary>

```
Web search results for query: "Khronos 3D Commerce asset creation guidelines texel density PBR safe colors validator github"

Links: [{"title":"how do we solve the challenges of gltf asset creation bof","url":"https://www.khronos.org/developers/linkto/how-do-we-solve-the-challenges-of-gltf-asset-creation-bof"},{"title":"Version 1.0.0","url":"https://github.com/mlimper/3DC-Asset-Creation/blob/main/asset-creation-guidelines/RealtimeAssetCreationGuidelines.md"},{"title":"3dc validator","url":"https://www.github.com/MikeFesta/3dc-validator"},{"title":"# Khronos 3D Commerce Asset Validator","url":"https://cdn.jsdelivr.net/npm/@mikefesta/3dc-validator@1.0.0/README.md"},{"title":"how do we solve the challenges of gltf asset creation","url":"https://www.khronos.org/developers/linkto/how-do-we-solve-the-challenges-of-gltf-asset-creation"},{"title":"Khronos 3D Commerce Asset Validator","url":"https://www.npmjs.org/package/@mikefesta/khronos-3d-commerce-validator"},{"title":"Khronos 3D Commerce Asset Creation Models Specification Registry","url":"https://registry.khronos.org/3DCommerce/AssetCreation"},{"title":"3d commerce working group releases sneak peek into upcoming real time asset creation guidelines","url":"https://www.khronos.org/news/permalink/3d-commerce-working-group-releases-sneak-peek-into-upcoming-real-time-asset-creation-guidelines"},{"title":"efficient asset creation and optimization for 3d commerce and beyond","url":"https://www.khronos.org/developers/linkto/efficient-as
... [2777 more characters cut]
```

</details>

<details><summary>result: WebSearch</summary>

```
Web search results for query: "Lagarde blog "feeding a physically based shading model" DONTNOD chart seblagarde"

Links: [{"title":"# Moving Frostbite to Physically Based Rendering 3.0","url":"https://cgvr.informatik.uni-bremen.de/teaching/cg_literatur/Moving Frostbite to Physically Based Rendering 3.0, 2014, Sebastien Lagarde.pdf"},{"title":"Physically Based Rendering","url":"https://reference.wolfram.com/language/tutorial/PhysicallyBasedRendering.html"},{"title":"Professional Documents","url":"https://www.scribd.com/document/450243605/PBR"},{"title":"arxiv.org","url":"https://arxiv.org/pdf/2512.23696"},{"title":"Physically based rendering","url":"https://Www.wikipedia.org/wiki/Physically_based_rendering"},{"title":"arxiv.org","url":"https://arxiv.org/pdf/2512.23696v1"},{"title":"google.github.io","url":"https://google.github.io/filament/main/filament.html"},{"title":"Naty Hoffman   s2013 pbs physics math notes","url":"https://cgvr.cs.uni-bremen.de/teaching/cg_literatur/Naty Hoffman - s2013_pbs_physics_math_notes.pdf"},{"title":"OpenPBR: Novel Features and Implementation Details","url":"https://arxiv.org/html/2512.23696v2"},{"title":"google.github.io","url":"https://google.github.io/filament/Filament.md.html"}]

The search didn't turn up Sébastien Lagarde's blog post "Feeding a physically based shading model" or a DONTNOD chart page. I ran one query, so a different phrasing might find them.

What came back is related but indirect:

- **Lagarde's Frostbite paper:** A 2014 PDF
... [918 more characters cut]
```

</details>

**tool call:** WebFetch

```
Summarize what the chart contains: albedo / base color sRGB ranges for dielectrics and metals, any darkest/brightest values (coal, snow), roughness guidance.
```

**tool call:** WebFetch

```
Extract any numeric recommendations: texel density, PBR safe color ranges (base color min/max sRGB), metallic values, texture resolution. Quote numbers.
```

**tool call:** WebFetch

```
Extract the numeric PBR validation guidance: dark albedo floor (sRGB, strict and tolerant), brightest albedo, metal reflectance range sRGB, dielectric F0, roughness guidance, and texel density guidance if any. Quote numbers.
```

<details><summary>result: WebFetch</summary>

```
The chart's numeric values for coal and snow are not in the text. They appear only as sample swatches in the image, so I can't confirm their exact sRGB values.

**Base color (albedo), sRGB 0-255**
- **Dielectrics (non-metals):** The diffuse base color should fall within the first gradient, roughly 50 to 243. The author notes that some sample values were lowered slightly to account for specular highlights present during capture.
- **Metals:** The reflectance range is 186 to 255. The chart doesn't display this range, but it gives example values below a grey square.
- **Darkest and brightest values:** The text doesn't name specific darkest or brightest materials. It mentions clean cement as an example where color and luminance don't match perfectly. Coal and snow would be found in the image swatches.

**Metallic**
- A monochrome linear parameter with a 0-1 range, shown as a 0-255 gradient.

**Roughness guidance**
- The chart uses "Disney roughness," which is perceptually linear, rather than raw GGX roughness.
- At runtime, GGX roughness = Disney roughness × Disney roughness. Equivalently, Disney roughness = sqrt(roughness).
- The gradient runs from smooth (0) to rough (1), with red markers every 0.1 and example spheres showing in-engine results.
- The values are tied to Unreal Engine 4's BRDF and may not transfer to other engines or offline renderers.
```

</details>

<details><summary>result: WebFetch</summary>

```
The page has no values for texel density, base color sRGB ranges, or metallic values. It does give texture resolutions, triangle and file-size limits, and some scale figures.

**Not specified on this page**
- **Texel density:** The page says tiled UVs should use Real-World Scale and be normalized for even texture density, but gives no numeric target.
- **Base color min/max (sRGB):** No numeric range. It only says to use sRGB color space for Base Color and Emissive textures.
- **Metallic values:** No numeric values. Metalness is described qualitatively, and the page recommends using a single value instead of a texture when a texture would be a solid value.

**Texture resolution**
- BaseColor, ORM, and Emissive maps: "Use `1024*1024` (1K) or `2048*2048` (2K)."
- Normal maps: 2K recommended.
- Use power-of-2 resolutions; square aspect ratio is not required.

**Other numeric recommendations**
- Triangle count: 100,000 triangles or less per publishing target.
- File size: "Ideally less than 5MB" per publishing target.
- Glass approximation: force 30% opacity.
- Scale: 1 unit = 1 meter when possible (e.g., 1 inch = 0.0254 meters).
- Placement: most assets centered bottom at world coordinate 0,0,0.
- High-valence vertices: avoid vertices with 10+ connected edges.
```

</details>

<details><summary>result: WebFetch</summary>

```
**Albedo (base color / diffuse, sRGB)**
- **Dark floor:** 30 sRGB (tolerant) to 50 sRGB (strict). Quote: "should not be lower than 30 sRGB (tolerant range) to 50 sRGB (strict range)." Raw metal in the specular/glossiness diffuse map may be 0.0.
- **Brightest value:** 240 sRGB maximum.

**Metal reflectance**
- 70–100% specular, which maps to 180–255 sRGB. Quote: "around 70-100% specular, which we can map to an sRGB range of 180-255."

**Dielectric F0**
- Common dielectrics: 0.02–0.05 linear (2–5%), or 40–75 sRGB.
- Default when no IOR is available: 0.04 (4%).
- Gemstones: 0.05–0.17 linear. Liquids: 0.02–0.04 linear.
- Metal/roughness specularLevel: input range 0.0–0.08, remapped in the shader so 0.5 equals 4%.

**Metallic map threshold (related check)**
- Raw metal is white, in the 235–255 sRGB range. Gray values below 235 mean the base color metal reflectance should be lowered.

**Roughness**
- No numeric values are given. Black (0.0) is smooth and white (1.0) is rough. The guide describes roughness as a subjective, artistic choice.

**Texel density**
- No numeric values are given. The guide only says UVs should have density adequate for the document resolution to minimize edge artifacts.
```

</details>

**tool call:** WebSearch

```
{
 "query": "Lavoué Bonneel Farrugia Soler \"Perceptual quality of BRDF approximations: dataset and metrics\" Eurographics 2021",
 "mode": "standard"
}
```

**tool call:** WebFetch

```
Title, authors, year, venue, what was measured (texture resolution reduction of which maps? diffuse, normal, specular?), psychophysical method, and key result.
```

**tool call:** WebSearch

```
{
 "query": "Guarnera Ghosh \"Perceptually validated cross-renderer analytical BRDF parameter remapping\" TVCG",
 "mode": "standard"
}
```

**tool call:** WebSearch

```
{
 "query": "Serrano Gutierrez Myszkowski Seidel Masia \"An intuitive control space for material appearance\" 2016",
 "mode": "standard"
}
```

<details><summary>result: WebFetch</summary>

```
- **Title:** Selecting texture resolution using a task-specific visibility metric
- **Authors:** Krzysztof Wolski, Daniele Giunchi, Shinichi Kinuwaki, Piotr Didyk, Karol Myszkowski, Anthony Steed, Rafał K. Mantiuk
- **Year:** Not stated directly. The page footer says "Copyright 2018."
- **Venue:** Not stated. The page links to a University of Cambridge repository for the paper.
- **What was measured:** The page says the method is applied to optimizing "the resolution of various textures, such as albedo and normal maps." It does not mention specular maps or give a full list of map types.
- **Psychophysical method:** The page says only that the dataset is refined "with the help of an efficient perceptual experiment." It does not describe the experimental procedure.
- **Key result:** The page gives no quantitative results. It describes the approach: generate a large dataset with an existing visibility metric, refine it with a perceptual experiment, and retune the metric on the refined data. It says this is demonstrated in a game engine. The full paper or supplemental material would be needed for specific findings.
```

</details>

<details><summary>result: WebSearch</summary>

```
Web search results for query: "Lavoué Bonneel Farrugia Soler "Perceptual quality of BRDF approximations: dataset and metrics" Eurographics 2021"

Links: [{"title":"Perceptual Quality of BRDF Approximations: Dataset and Metrics","url":"https://diglib.eg.org/items/ea9fae35-7015-4ce0-9a9c-78a816452298/full"},{"title":"Perceptual Quality of BRDF Approximations: Dataset and Metrics","url":"https://diglib.eg.org:443/handle/10.1111/cgf142636"},{"title":"Perceptual Quality of BRDF Approximations: Dataset and Metrics","url":"https://diglib7.eg.org/items/ea9fae35-7015-4ce0-9a9c-78a816452298/full"},{"title":"Perceptual quality of BRDF approximations: dataset and metrics","url":"https://perso.liris.cnrs.fr/guillaume.lavoue/data/BRDFs/"},{"title":"v40i2pp327 338","url":"https://diglib7.eg.org/bitstream/handle/10.1111/cgf142636/v40i2pp327-338.pdf"},{"title":"Perceptual quality of BRDF approximations: dataset and metrics","url":"https://hal.archives-ouvertes.fr/hal-03128383v1"},{"title":"PQBA : Perceptual Quality of BRDF Approximations - version1","url":"https://datasets.liris.cnrs.fr/node/58"},{"title":"perceptual quality of brdf approximations dataset and metrics","url":"https://researchportal.ip-paris.fr/en/publications/perceptual-quality-of-brdf-approximations-dataset-and-metrics/"},{"title":"PQBA : Perceptual Quality of BRDF Approximations - version1","url":"https://datasets.liris.cnrs.fr/pqba-perceptual-quality-brdf-approximations-version1"},{"title":"BVQM CGF supplementary","url":"ht
... [1662 more characters cut]
```

</details>

<details><summary>result: WebSearch</summary>

```
Web search results for query: "Guarnera Ghosh "Perceptually validated cross-renderer analytical BRDF parameter remapping" TVCG"

Links: [{"title":"eprints.whiterose.ac.uk","url":"https://eprints.whiterose.ac.uk/id/eprint/153581/"},{"title":"perceptually validated accepted TVCG","url":"https://eprints.whiterose.ac.uk/id/eprint/153581/1/perceptually_validated_accepted_TVCG.pdf"},{"title":"eprints.whiterose.ac.uk","url":"https://eprints.whiterose.ac.uk/153581"},{"title":"perceptually validated accepted TVCG","url":"https://eprints.whiterose.ac.uk/153581/1/perceptually_validated_accepted_TVCG.pdf"},{"title":"Loughborough University","url":"https://repository.lboro.ac.uk/articles/journal_contribution/Perceptually_validated_cross-renderer_analytical_BRDF_parameter_remapping/9402329"},{"title":"Dasha-2019-accepted_TVCG-Li.pdf (38.26 MB)","url":"https://dspace.lboro.ac.uk/2134/36699"},{"title":"perceptually validated cross+%2817%29","url":"https://ntnuopen.ntnu.no/ntnu-xmlui/bitstream/handle/11250/2588167/perceptually-validated-cross+%2817%29.pdf?sequence=2"},{"title":"Perceptually validated analytical BRDFs parameters remapping%20(1)","url":"https://ntnuopen.ntnu.no/ntnu-xmlui/bitstream/handle/11250/2589664/Perceptually_validated_analytical_BRDFs_parameters_remapping%20(1).pdf?sequence=4"},{"title":"katalog.lib.cas.cz","url":"https://katalog.lib.cas.cz/KNAV/EdsRecord/cmedm,30571640"},{"title":"Perceptually Validated Cross-Renderer Analytical BRDF Parameter Remapping","url":"https://
... [1647 more characters cut]
```

</details>

<details><summary>result: WebSearch</summary>

```
Web search results for query: "Serrano Gutierrez Myszkowski Seidel Masia "An intuitive control space for material appearance" 2016"

Links: [{"title":"An intuitive control space for material appearance","url":"https://arxiv.org/pdf/1806.04950"},{"title":"An intuitive control space for material appearance","url":"https://zaguan.unizar.es/record/61921?ln=en"},{"title":"history.siggraph.org","url":"https://history.siggraph.org/?p=210533"},{"title":"unizar.es","url":"https://zaguan.unizar.es/record/61921/export/hm?ln=fr"},{"title":"An intuitive control space for material appearance","url":"https://zaguan.unizar.es/record/61921"},{"title":"item 2642602 4","url":"https://pure.mpg.de/pubman/item/item_2642602_4"},{"title":"<?xml version=\"1.0\" encoding=\"UTF-8\"?>","url":"https://zaguan.unizar.es/record/61921/export/xd?ln=es"},{"title":"pure.mpg.de","url":"https://pure.mpg.de/pubman/item/item_2642602_3/component/file_2642601/arXiv%3A1806.04950.pdf"},{"title":"Computer Science > Graphics","url":"https://arxiv.org/abs/1806.04950v1"},{"title":"zaguan.unizar.es","url":"https://zaguan.unizar.es/record/61921/export/hx"}]

The paper is by Ana Serrano, Diego Gutierrez, Karol Myszkowski, Hans-Peter Seidel, and Belen Masia. It was published in 2016 in ACM Transactions on Graphics, vol. 35, no. 6, and presented at SIGGRAPH Asia 2016 (DOI 10.1145/2980179.2980242). An arXiv preprint (1806.04950) followed in 2018.

- **Core contribution:** The authors built a control space for editing captured BR
... [1017 more characters cut]
```

</details>

## Agent

I found citable sources for all four areas. The practice that best fits your plan is the TMQA dataset by Nehmé et al.: they degrade textured meshes step by step and collect crowd scores for each step. Edge-wear width is the one metric with no published standard or study behind it. I found no GDC or SIGGRAPH talk on automated *material* QA. The closest are the 3DC validator and a SIGGRAPH 2018 asset-QA talk.

## Sources

| Title | Authors | Year | URL / ID | Why useful |
|---|---|---|---|---|
| The PBR Guide, Part 2 | Wes McDermott (Allegorithmic/Adobe) | 2018 | adobe.com/learn/substance-3d-designer/web/the-pbr-guide-part-2 | Albedo floor 30 sRGB (tolerant) to 50 (strict), ceiling 240; metal reflectance 180–255 sRGB; dielectric F0 0.02–0.05 (40–75 sRGB). It gives **no numeric roughness or texel-density ranges**. |
| DONTNOD PBR chart for UE4 | Sébastien Lagarde | 2014 | seblagarde.wordpress.com/2014/04/14/dontnod-physically-based-rendering-chart-for-unreal-engine-4/ | Dielectric albedo about 50–243 sRGB, metal 186–255; roughness is perceptually linear ("Disney") and GGX α = r². |
| Unity Material Validator (Built-In pipeline) | Unity | current | docs.unity3d.com/Manual/MaterialValidator.html | A working per-pixel validator: albedo luminance 50–243 / 186–255, specular range checks, and a "pure metal" check. Its ranges are configurable. The numbers differ between versions of the docs. |
| Khronos 3D Commerce Asset Creation Guidelines + 3DC Validator | Khronos 3DC WG; validator by Mike Festa | 2020+ | github.com/KhronosGroup/3DC-Validator (moved from MikeFesta/3dc-validator) | Automated checks for texel density (px/m) and "PBR safe colors". I did not verify its default thresholds; they are in Schema.ts. |
| Moving Frostbite to PBR | Lagarde, de Rousiers | 2014 | blog.selfshadow.com/publications/s2014-shading-course/ | Studio case study. Its slides list building validation tools as part of the PBR move. I did not read its validation section. |
| A Holistic Approach to Asset Quality and Efficiency | Bengio et al. | 2018 | history.siggraph.org (2018 Talks, Bengio PDF) | A studio "sanity-check" gate that every model and texture passes through. This is the closest studio-QA talk I found. |
| Texel-density practice | forums (Unreal, Polycount) | n/a | forums.unrealengine.com/t/texel-density-standards-for-aaa-first-person-shooter-games/1646118 | **There is no official standard.** Community norms are about 512 px/m for third person and 1024 px/m or more for first person. Treat these as unreliable. |
| Parametric texture model (joint wavelet statistics) | Portilla, Simoncelli | 2000 | IJCV 40(1); cns.nyu.edu/pub/eero/portilla99.pdf | Hand-crafted, interpretable texture statistics (per-band marginals, autocorrelation, cross-scale correlations) that you can compare between two textures. |
| Texture synthesis using CNNs (Gram matrices) | Gatys, Ecker, Bethge | 2015 | NeurIPS 2015 | Gram-matrix texture statistics; also the loss used in MATch. |
| LPIPS | Zhang, Isola, Efros, Shechtman, Wang | 2018 | arXiv:1801.03924 | A learned perceptual distance, calibrated on 484k human judgments. |
| DISTS | Ding, Ma, Wang, Simoncelli | 2020 | arXiv:2004.07728 | A perceptual metric designed to tolerate texture resampling. It suits comparing two different crops of "the same material", which is your case. |
| SIFID (in SinGAN) / critiques | Shaham et al.; Local Padding paper | 2019 / 2023 | arXiv:1905.01164; arXiv:2309.02340 | A per-image FID on internal patch statistics. Papers report high variance and weak correlation with human judgment, so use it with care. |
| Subjective & objective VQA of textured 3D meshes | Guo, Vidal, Cheng, Basu, Baskurt, Lavoué | 2016 | ACM TAP 14(2); arXiv:2102.03982 | Paired-comparison study (2AFC style). Its metrics are linear combinations of a geometry term and a texture term. |
| Textured Mesh Quality Assessment (TMQA) + Graphics-LPIPS | Nehmé, Dupont, Farrugia, Le Callet, Lavoué | 2023 | arXiv:2202.02397 (ACM TOG) | About 343k distorted meshes and 148k crowd ratings. It is a degradation ladder with a public dataset, and Graphics-LPIPS is trained on rendered images. |
| SJTU-TMQA | Cui et al. | 2023 | arXiv:2309.15675 | 945 distorted textured meshes; best objective metric correlates only about 0.6 with ratings. Shows that the off-the-shelf metrics it tested are weak. |
| Selecting texture resolution using a task-specific visibility metric (VisTexRes) | Wolski, …, Myszkowski, Steed, Mantiuk | 2019 | texture-metrics.mpi-inf.mpg.de | Visibility thresholds for reducing albedo and normal-map resolution in a game engine. It is a JND ladder for texture resolution. |
| Perceptual quality of BRDF approximations | Lavoué, Bonneel, Farrugia, Soler | 2021 | CGF 40(2), doi:10.1111/cgf.142636 | 84k judgments; shows that L2 distances on the BRDF correlate poorly with perception and that image-space metrics do better. Data and code are public. |
| Visual equivalence | Ramanarayanan, Ferwerda, Walter, Bala | 2007 | SIGGRAPH 2007 / TOG 26(3) | Argues for testing "looks equivalent" rather than "no visible difference". That is the right target for a judge that compares you with a reference. |
| Perceptually validated cross-renderer BRDF remapping | D. Guarnera, G.C. Guarnera, Toscani, …, Gegenfurtner | 2018 | IEEE TVCG 26(6) | Parameter search driven by a perceptual metric, then validated with user studies and psychometric scaling. |
| An intuitive control space for material appearance | Serrano, Gutierrez, Myszkowski, Seidel, Masia | 2016 | arXiv:1806.04950 | 56k ratings mapping BRDF parameters to perceptual attributes. Data is public. |
| A psychophysically based model of surface gloss | Ferwerda, Pellacini, Greenberg | 2001 | graphics.cornell.edu/pubs/2001/FPG01.pdf | A classic perceptually uniform gloss space built from a parameter sweep with scaling. |
| MATch | Shi, Li, Hašan, Sunkavalli, Boubekeur, Měch, Matusik | 2020 | match.csail.mit.edu (TOG) | Fits procedural-graph parameters to a photo using a Gram/style loss. This is a defined "distance to reference material". |
| Node Graph Optimization Using Differentiable Proxies | Hu, Guerrero, Hašan, Rushmeier, Deschaintre | 2022 | github.com/yiwei-hu/DiffProxy | Same idea as MATch, but it also handles non-differentiable nodes. |
| Inverse procedural modeling pipeline for SVBRDF maps | Hu, He, Deschaintre, Dorsey, Rushmeier | 2022 | arXiv:2109.06395 | Fits procedural parameters to each SVBRDF map separately. |
| MatFormer | Guerrero, Hašan, Sunkavalli, Měch, Boubekeur, Mitra | 2022 | arXiv:2207.01044 | Generative model of material graphs; reports quantitative material-quality comparisons. |
| VLMaterial | Li, Wu, et al. | 2025 | arXiv:2501.18623 | Generates **Blender** procedural material programs from images, with an open dataset. Closest to your stack. |
| MatSynth | Vecchio, Deschaintre | 2024 | arXiv:2401.06056 | 4,069 CC0 4K PBR materials, including Poly Haven and AmbientCG. You could use it as the reference set for per-category statistics. |
| Visual perception of materials and their properties | R. Fleming | 2014 | Vision Research | **Partly unconfirmed:** the paper is widely cited, but my searches did not return its page or DOI. I believe it is vol. 94, pp. 62–75, but I have not verified that. |

## Metrics to compute on your assets vs the references

1. **Albedo validity and range.** Fraction of pixels outside 30/50–240 sRGB for dielectrics and outside 180–255 for metals, plus the 1st, 50th and 99th percentiles of albedo luminance. Sources: PBR Guide Part 2, the DONTNOD chart, Unity Material Validator.
2. **Texel density (px/m).** Median and spread across faces, compared with the same measure on the reference GLBs. Your target should be set from the references themselves, because no published standard exists. Sources: Khronos 3DC Validator; Wolski 2019 for whether the difference is visible.
3. **Roughness map histogram.** Mean, standard deviation, percentiles, and the Wasserstein distance to the histograms of the matching MatSynth / Poly Haven category. Compare in Disney (perceptually linear) space, not raw α. Sources: the DONTNOD chart (r vs α); Lavoué 2021 (image-space metrics beat raw parameter distance).
4. **Normal and height energy per frequency band.** Variance per steerable-pyramid or wavelet subband (octaves in cycles per metre), compared band by band with the reference. Sources: Portilla & Simoncelli 2000; VisTexRes for which bands are visible.
5. **Texture-statistic distance.** VGG Gram-matrix distance or the Portilla–Simoncelli statistic vector, computed on albedo, roughness and normal maps separately. Sources: Gatys 2015; the MATch loss.
6. **Perceptual distance between renders.** DISTS (tolerant of resampling) and Graphics-LPIPS between matched turntable renders of your asset and the reference. Use SIFID only as a secondary check. Sources: Ding 2020, Nehmé 2023, Shaham 2019 plus its critiques.
7. **Calibrating the degradation ladder.** Sweep normal strength, resolution, roughness variance and bevel width on a good reference asset. Plot each metric above against those steps and against 2AFC results, then fit psychometric curves and read thresholds at 75% correct. A metric is only a valid judge if it is monotonic along the ladder. Sources: TMQA (Nehmé 2023), Guo 2016 (paired comparison), Guarnera 2018 (psychometric scaling), visual equivalence (Ramanarayanan 2007).
8. **Edge-wear width (mm) and coverage fraction.** Computed from your curvature-masked chip regions and compared with chip widths measured on worn scan references. **No published source covers this;** you would have to derive the reference distribution yourself from Poly Haven scans.

Other caveats:
- **Unity docs:** they disagree on numbers between versions; some legend tables give 40–75 / 155–255, which look like specular ranges rather than albedo.
- **Substance Designer:** I could not find the default thresholds of its PBR Validate node.
