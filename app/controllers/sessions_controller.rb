class SessionsController < ApplicationController
  rate_limit to: 10, within: 3.minutes, only: :create

  def create
    user = User.find_by(email: normalized_email)

    if user&.authenticate(session_params[:password])
      user_session = user.sessions.create!

      render json: {
        user: user_payload(user),
        session: {
          raw_token: user_session.raw_token
        }
      }, status: :created
    else
      render json: { error: "Invalid email or password" }, status: :unauthorized
    end
  end

  def destroy
    raw_token = extract_raw_token

    if raw_token.blank?
      render json: { error: "Unauthorized" }, status: :unauthorized
      return
    end

    user_session = Session.lookup(raw_token)

    if user_session
      user_session.revoke!
      head :no_content
    else
      render json: { error: "Unauthorized" }, status: :unauthorized
    end
  end

  private

    def session_params
      params.require(:session).permit(:email, :password)
    end

    def normalized_email
      session_params[:email].to_s.strip.downcase
    end
end
