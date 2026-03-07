class RegistrationsController < ApplicationController
  rate_limit to: 10, within: 3.minutes, only: :create

  def create
    user = User.new(user_params)

    if user.save
      session = user.sessions.create!

      render json: {
        user: user_payload(user),
        session: {
          raw_token: session.raw_token # ephemeral token
        }
      }, status: :created
    else
      render json: { errors: user.errors }, status: :unprocessable_entity # TODO: change to generic - not "has already been taken"
    end
  end

  private

    def user_params
      params.require(:user).permit(:name, :email, :password, :password_confirmation)
    end
end
