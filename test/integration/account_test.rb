require "test_helper"

class AccountTest < ActionDispatch::IntegrationTest
  def create_user(overrides = {})
    defaults = {
      name: "Test User",
      email: "user-#{SecureRandom.hex(4)}@example.com",
      password: "password123",
      password_confirmation: "password123"
    }

    User.create!(defaults.merge(overrides))
  end

  def auth_headers_for(user)
    user_session = user.sessions.create!
    { "Authorization" => "Bearer #{user_session.raw_token}" }
  end

  test "shows account details for authenticated user" do
    user = create_user(email: "jane.doe@example.com")

    get account_url, headers: auth_headers_for(user)

    assert_response :success

    body = response.parsed_body
    assert_equal user.email, body.dig("user", "email")
  end

  test "rejects account show when unauthenticated" do
    get account_url

    assert_response :unauthorized
  end

  test "updates account details for authenticated user" do
    user = create_user(email: "jane.doe@example.com")

    payload = {
      user: {
        name: "New Name",
        email: "new.email@example.com"
      }
    }

    patch account_url, params: payload, as: :json, headers: auth_headers_for(user)

    assert_response :success

    user.reload
    assert_equal "New Name", user.name
    assert_equal "new.email@example.com", user.email
  end

  test "returns errors for invalid update" do
    user = create_user(email: "jane.doe@example.com")

    payload = {
      user: {
        email: ""
      }
    }

    patch account_url, params: payload, as: :json, headers: auth_headers_for(user)

    assert_response :unprocessable_entity

    user.reload
    assert_equal "jane.doe@example.com", user.email

    body = response.parsed_body
    assert_includes body.dig("errors", "email"), "can't be blank"
  end
end
