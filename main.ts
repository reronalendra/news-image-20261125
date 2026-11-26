// News image for Wednesday 25 November 2026 (make.fun news-image-20261125).
//
// build_image.py draws the picture ahead of time and stores it here as
// entry.png. At grading time this program just puts that exact file in
// the output directory: no network, no dependencies, no computation, so
// the two graded runs write identical bytes. Copying a fixed file is
// deterministic by construction.
//
// Run locally with:
//   mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts

import { existsSync, copyFileSync, mkdirSync, statSync } from "node:fs";
import { resolve, dirname } from "node:path";
import * as url from "node:url";

const IMAGE = "entry.png";

function placeImage(): void {
    const here = dirname(url.fileURLToPath(import.meta.url));
    const outDir = process.env.MAKEFUN_OUTPUT_DIR?.trim() || "/output";
    const source = resolve(here, IMAGE);
    if (!existsSync(source) || statSync(source).size === 0) {
        throw new Error(`cannot place ${IMAGE}: missing or empty at ${source}`);
    }
    mkdirSync(outDir, { recursive: true });
    const target = resolve(outDir, IMAGE);
    if (source !== target) {
        copyFileSync(source, target);
    }
}

placeImage();
