-- CreateTable
CREATE TABLE "Photo" (
    "id" SERIAL NOT NULL,
    "externalId" INTEGER NOT NULL,
    "width" INTEGER NOT NULL,
    "height" INTEGER NOT NULL,
    "url" TEXT NOT NULL,
    "photographer" TEXT NOT NULL,
    "photographer_url" TEXT NOT NULL,
    "photographer_id" INTEGER NOT NULL,
    "alt" TEXT NOT NULL,

    CONSTRAINT "Photo_pkey" PRIMARY KEY ("id")
);

-- CreateIndex
CREATE UNIQUE INDEX "Photo_externalId_key" ON "Photo"("externalId");
