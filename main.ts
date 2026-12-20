// Tucked Into the Stocking, Harness Half On
//
// Entry program for the make.fun bounty "One Image: Santa's Reindeer
// Caught Napping on the Job". The picture itself (entry.png, drawn at
// build time by draw.py with Pillow) ships in this repository; this
// program's whole job is to place it where the grader looks:
// $MAKEFUN_OUTPUT_DIR/entry.png, defaulting to /output/entry.png.
//
// Node standard library only, no network, no other runtime: the
// grader's plain Node 22 image is all this needs.

import { copyFileSync, mkdirSync, statSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

// The gate: a whole PNG, at most 1024x1024 and 1 MiB. entry.png is
// 1024x1024 and well under the size cap; refuse to ship anything else
// so a broken build fails loudly here instead of at the gate.
const MAX_BYTES = 1024 * 1024;

const here = dirname(fileURLToPath(import.meta.url));
const source = join(here, "entry.png");
const outputDir = process.env.MAKEFUN_OUTPUT_DIR || "/output";
const destination = join(outputDir, "entry.png");

const sourceBytes = statSync(source).size;
if (sourceBytes === 0 || sourceBytes > MAX_BYTES) {
  throw new Error(`entry.png is ${sourceBytes} bytes, outside the gate`);
}

mkdirSync(outputDir, { recursive: true });
copyFileSync(source, destination);

const writtenBytes = statSync(destination).size;
if (writtenBytes !== sourceBytes) {
  throw new Error(`copy truncated: ${writtenBytes} of ${sourceBytes} bytes`);
}
console.log(`wrote ${destination} (${writtenBytes} bytes)`);
