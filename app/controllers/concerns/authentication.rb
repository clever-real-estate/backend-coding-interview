module Authentication
  extend ActiveSupport::Concern

  included do
    private
  end

  def authenticate_user!
    raw_token = extract_raw_token
    @current_session = raw_token.present? ? Session.lookup(raw_token) : nil
    @current_user = @current_session&.user

    return if @current_user

    render json: { error: "Unauthorized" }, status: :unauthorized
  end

  def current_user
    @current_user
  end

  def current_session
    @current_session
  end

  def extract_raw_token
    auth_header = request.headers["Authorization"].to_s
    return auth_header.delete_prefix("Bearer ").strip if auth_header.start_with?("Bearer ")

    nil
  end
end
