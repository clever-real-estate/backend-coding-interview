describe("photo.controller", () => {
  let createPhoto: any;
  let getPhotos: any;
  let getPhotoById: any;
  let updatePhoto: any;
  let deletePhoto: any;

  const mockService = {
    create: jest.fn(),
    getAll: jest.fn(),
    getById: jest.fn(),
    update: jest.fn(),
    delete: jest.fn(),
  };

  const mockResponse = () => {
    const res: any = {};
    res.status = jest.fn().mockReturnValue(res);
    res.json = jest.fn().mockReturnValue(res);
    res.send = jest.fn().mockReturnValue(res);
    return res;
  };

  beforeEach(async () => {
    jest.resetModules();
    jest.clearAllMocks();

    jest.doMock("../repositories/photo.repo", () => ({
      createPhotoRepo: () => mockService,
      PRISMA_RECORD_NOT_FOUND_ERROR: "P2025",
    }));

    const controller = await import("../controllers/photo.controller");

    createPhoto = controller.createPhoto;
    getPhotos = controller.getPhotos;
    getPhotoById = controller.getPhotoById;
    updatePhoto = controller.updatePhoto;
    deletePhoto = controller.deletePhoto;
  });

  describe("createPhoto", () => {
    const validBody = {
      externalId: 1,
      width: 100,
      height: 200,
      url: "http://example.com",
      photographer: "John",
      photographerUrl: "http://john.com",
      photographerId: 99,
      alt: "Test photo",
    };

    it("returns 400 if fields missing", async () => {
      const req: any = { body: {} };
      const res = mockResponse();

      await createPhoto(req, res);

      expect(res.status).toHaveBeenCalledWith(400);
    });

    it("creates photo and returns 201", async () => {
      const req: any = { body: validBody };
      const res = mockResponse();

      mockService.create.mockResolvedValue({ id: 1, ...validBody });

      await createPhoto(req, res);

      expect(mockService.create).toHaveBeenCalled();
      expect(res.status).toHaveBeenCalledWith(201);
    });

    it("returns 500 on error", async () => {
      const req: any = { body: validBody };
      const res = mockResponse();

      mockService.create.mockRejectedValue(new Error());

      await createPhoto(req, res);

      expect(res.status).toHaveBeenCalledWith(500);
    });
  });

  describe("getPhotos", () => {
    it("returns 200 with photos", async () => {
      const req: any = {};
      const res = mockResponse();

      mockService.getAll.mockResolvedValue([{ id: 1 }]);

      await getPhotos(req, res);

      expect(res.status).toHaveBeenCalledWith(200);
    });

    it("returns 500 on error", async () => {
      const req: any = {};
      const res = mockResponse();

      mockService.getAll.mockRejectedValue(new Error());

      await getPhotos(req, res);

      expect(res.status).toHaveBeenCalledWith(500);
    });
  });

  describe("getPhotoById", () => {
    it("returns 200 if found", async () => {
      const req: any = { params: { id: "1" } };
      const res = mockResponse();

      mockService.getById.mockResolvedValue({ id: 1 });

      await getPhotoById(req, res);

      expect(res.status).toHaveBeenCalledWith(200);
    });

    it("returns 404 if not found", async () => {
      const req: any = { params: { id: "1" } };
      const res = mockResponse();

      mockService.getById.mockResolvedValue(null);

      await getPhotoById(req, res);

      expect(res.status).toHaveBeenCalledWith(404);
    });

    it("returns 500 on error", async () => {
      const req: any = { params: { id: "1" } };
      const res = mockResponse();

      mockService.getById.mockRejectedValue(new Error());

      await getPhotoById(req, res);

      expect(res.status).toHaveBeenCalledWith(500);
    });
  });

  describe("updatePhoto", () => {
    const validBody = {
      externalId: 1,
      width: 100,
      height: 200,
      url: "http://example.com",
      photographer: "John",
      photographerUrl: "http://john.com",
      photographerId: 99,
      alt: "Updated",
    };

    it("returns 400 if fields missing", async () => {
      const req: any = { params: { id: "1" }, body: {} };
      const res = mockResponse();

      await updatePhoto(req, res);

      expect(res.status).toHaveBeenCalledWith(400);
    });

    it("returns updated photo", async () => {
      const req: any = { params: { id: "1" }, body: validBody };
      const res = mockResponse();

      mockService.update.mockResolvedValue({ id: 1, ...validBody });

      await updatePhoto(req, res);

      expect(res.json).toHaveBeenCalled();
    });

    it("returns 404 on P2025", async () => {
      const req: any = { params: { id: "1" }, body: validBody };
      const res = mockResponse();

      mockService.update.mockRejectedValue({ code: "P2025" });

      await updatePhoto(req, res);

      expect(res.status).toHaveBeenCalledWith(404);
    });

    it("returns 500 on other error", async () => {
      const req: any = { params: { id: "1" }, body: validBody };
      const res = mockResponse();

      mockService.update.mockRejectedValue(new Error());

      await updatePhoto(req, res);

      expect(res.status).toHaveBeenCalledWith(500);
    });
  });

  describe("deletePhoto", () => {
    it("returns 204 on success", async () => {
      const req: any = { params: { id: "1" } };
      const res = mockResponse();

      mockService.delete.mockResolvedValue({});

      await deletePhoto(req, res);

      expect(res.status).toHaveBeenCalledWith(204);
    });

    it("returns 404 on P2025", async () => {
      const req: any = { params: { id: "1" } };
      const res = mockResponse();

      mockService.delete.mockRejectedValue({ code: "P2025" });

      await deletePhoto(req, res);

      expect(res.status).toHaveBeenCalledWith(404);
    });

    it("returns 500 on other error", async () => {
      const req: any = { params: { id: "1" } };
      const res = mockResponse();

      mockService.delete.mockRejectedValue(new Error());

      await deletePhoto(req, res);

      expect(res.status).toHaveBeenCalledWith(500);
    });
  });
});
