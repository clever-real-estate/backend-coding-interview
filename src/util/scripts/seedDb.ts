const fs = require("fs");
import { parse } from "csv-parse";
import { prisma } from "../prisma";

async function readCSV() {
  const results = [];
  const parser = fs
    .createReadStream(`${process.cwd()}/photos.csv`)
    .pipe(parse({ delimiter: ",", from_line: 2 }));

  try {
    for await (const row of parser) {
      results.push({
        externalId: parseInt(row.at(0)),
        width: parseInt(row.at(1)),
        height: parseInt(row.at(2)),
        url: row.at(3),
        photographer: row.at(4),
        photographerUrl: row.at(5),
        photographerId: parseInt(row.at(6)),
        alt: row.at(-1),
      });
    }
    return results;
  } catch (error) {
    console.error("Error:", error.message);
    throw error;
  }
}

const main = async () => {
  const parsedAndCleanedLines = await readCSV().catch((error) => {
    console.error("Failed to read CSV:", error.message);
    process.exit(1);
  });

  for (const line of parsedAndCleanedLines) {
    await prisma.photo.create({
      data: {
        externalId: line.externalId,
        width: line.width,
        height: line.height,
        url: line.url,
        photographer: line.photographer,
        photographerUrl: line.photographerUrl,
        photographerId: line.photographerId,
        alt: line.alt,
      },
    });

    console.log("created photo:", line);
  }
};

main()
  .then(async () => {
    await prisma.$disconnect();
  })
  .catch(async (e) => {
    console.error(e);
    await prisma.$disconnect();
    process.exit(1);
  });
