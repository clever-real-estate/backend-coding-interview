class AccountsController < ApplicationController
  before_action :authenticate_user!

  def show
    render json: { user: user_payload(current_user) }
  end

  def update
    if current_user.update(account_params)
      render json: { user: user_payload(current_user) }
    else
      render json: { errors: current_user.errors }, status: :unprocessable_entity
    end
  end

  private

    def account_params
      params.require(:user).permit(:name, :email, :password, :password_confirmation)
    end
end
