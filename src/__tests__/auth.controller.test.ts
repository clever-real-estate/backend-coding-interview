describe("auth.controller", () => {
  let register: any;
  let login: any;

  const mockService = {
    getByEmail: jest.fn(),
    create: jest.fn(),
  };

  const mockBcrypt = {
    hash: jest.fn(),
    compare: jest.fn(),
  };

  const mockCreateToken = jest.fn();

  const mockResponse = () => {
    const res: any = {};
    res.status = jest.fn().mockReturnValue(res);
    res.json = jest.fn().mockReturnValue(res);
    return res;
  };

  beforeEach(async () => {
    jest.resetModules();
    jest.clearAllMocks();

    jest.doMock("../repositories/auth.repo", () => ({
      createAuthRepo: () => mockService,
    }));

    jest.doMock("bcrypt", () => mockBcrypt);

    jest.doMock("../auth/jwt", () => ({
      createToken: mockCreateToken,
    }));

    jest.doMock("../util/prisma", () => ({ prisma: {} }));

    const controller = await import("../controllers/auth.controller");
    register = controller.register;
    login = controller.login;
  });

  describe("register", () => {
    const validBody = { email: "test@example.com", password: "password123" };

    it("returns 400 if email or password missing", async () => {
      const req: any = { body: {} };
      const res = mockResponse();

      await register(req, res);

      expect(res.status).toHaveBeenCalledWith(400);
      expect(res.json).toHaveBeenCalledWith({
        error: "Missing email or password",
      });
    });

    it("returns 400 if user already exists", async () => {
      const req: any = { body: validBody };
      const res = mockResponse();

      mockService.getByEmail.mockResolvedValue({
        id: 1,
        email: validBody.email,
      });

      await register(req, res);

      expect(res.status).toHaveBeenCalledWith(400);
      expect(res.json).toHaveBeenCalledWith({ error: "User already exists" });
    });

    it("creates user and returns 201 with token", async () => {
      const req: any = { body: validBody };
      const res = mockResponse();

      mockService.getByEmail.mockResolvedValue(null);
      mockBcrypt.hash.mockResolvedValue("hashedPassword");
      mockService.create.mockResolvedValue({ id: 1, email: validBody.email });
      mockCreateToken.mockResolvedValue("mockToken");

      await register(req, res);

      expect(mockService.create).toHaveBeenCalledWith({
        email: validBody.email,
        password: "hashedPassword",
      });
      expect(mockCreateToken).toHaveBeenCalledWith({
        id: 1,
        email: validBody.email,
      });
      expect(res.status).toHaveBeenCalledWith(201);
      expect(res.json).toHaveBeenCalledWith({ token: "mockToken" });
    });

    it("returns 500 on error", async () => {
      const req: any = { body: validBody };
      const res = mockResponse();

      mockService.getByEmail.mockRejectedValue(new Error());

      await register(req, res);

      expect(res.status).toHaveBeenCalledWith(500);
      expect(res.json).toHaveBeenCalledWith({
        error: `Failed to register user ${validBody.email}`,
      });
    });
  });

  describe("login", () => {
    const validBody = { email: "test@example.com", password: "password123" };

    it("returns 400 if email or password missing", async () => {
      const req: any = { body: {} };
      const res = mockResponse();

      await login(req, res);

      expect(res.status).toHaveBeenCalledWith(400);
      expect(res.json).toHaveBeenCalledWith({
        error: "Missing email or password",
      });
    });

    it("returns 400 if user not found", async () => {
      const req: any = { body: validBody };
      const res = mockResponse();

      mockService.getByEmail.mockResolvedValue(null);

      await login(req, res);

      expect(res.status).toHaveBeenCalledWith(400);
      expect(res.json).toHaveBeenCalledWith({ error: "Invalid credentials" });
    });

    it("returns 400 if password invalid", async () => {
      const req: any = { body: validBody };
      const res = mockResponse();

      mockService.getByEmail.mockResolvedValue({
        id: 1,
        email: validBody.email,
        password: "hashed",
      });
      mockBcrypt.compare.mockResolvedValue(false);

      await login(req, res);

      expect(res.status).toHaveBeenCalledWith(400);
      expect(res.json).toHaveBeenCalledWith({ error: "Invalid credentials" });
    });

    it("returns 200 with token on success", async () => {
      const req: any = { body: validBody };
      const res = mockResponse();

      mockService.getByEmail.mockResolvedValue({
        id: 1,
        email: validBody.email,
        password: "hashed",
      });
      mockBcrypt.compare.mockResolvedValue(true);
      mockCreateToken.mockResolvedValue("mockToken");

      await login(req, res);

      expect(mockCreateToken).toHaveBeenCalledWith({
        id: 1,
        email: validBody.email,
      });
      expect(res.status).toHaveBeenCalledWith(200);
      expect(res.json).toHaveBeenCalledWith({ token: "mockToken" });
    });

    it("returns 500 on error", async () => {
      const req: any = { body: validBody };
      const res = mockResponse();

      mockService.getByEmail.mockRejectedValue(new Error());

      await login(req, res);

      expect(res.status).toHaveBeenCalledWith(500);
      expect(res.json).toHaveBeenCalledWith({
        error: `Failed to login user ${validBody.email}`,
      });
    });
  });
});
