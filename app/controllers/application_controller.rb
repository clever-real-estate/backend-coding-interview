class ApplicationController < ActionController::API
  include Authentication

  rate_limit to: 10, within: 1.minutes

  private

    def render_not_found
      render json: { error: "Photo not found" }, status: :not_found
    end

    def user_payload(user)
      {
        id: user.id,
        name: user.name,
        email: user.email
      }
    end
end
