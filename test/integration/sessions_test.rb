require "test_helper"

class SessionsTest < ActionDispatch::IntegrationTest
  def create_user(overrides = {})
    defaults = {
      name: "Test User",
      email: "user-#{SecureRandom.hex(4)}@example.com",
      password: "password123",
      password_confirmation: "password123"
    }

    User.create!(defaults.merge(overrides))
  end

  test "logs in with valid credentials and returns raw token" do
    user = create_user(email: "jane.doe@example.com")

    payload = {
      session: {
        email: "jane.doe@example.com",
        password: "password123"
      }
    }

    assert_difference -> { Session.count }, 1 do
      post session_url, params: payload, as: :json
    end

    assert_response :created

    body = response.parsed_body
    raw_token = body.dig("session", "raw_token")

    assert raw_token.present?
    assert_equal user.email, body.dig("user", "email")

    user_session = Session.lookup(raw_token)
    assert user_session.present?
    assert_equal user.id, user_session.user_id
  end

  test "rejects invalid credentials" do
    create_user(email: "jane.doe@example.com")

    payload = {
      session: {
        email: "jane.doe@example.com",
        password: "wrong-password"
      }
    }

    assert_no_difference -> { Session.count } do
      post session_url, params: payload, as: :json
    end

    assert_response :unauthorized

    body = response.parsed_body
    assert_equal "Invalid email or password", body["error"]
  end

  test "logs out by revoking the session" do
    user = create_user
    user_session = user.sessions.create!

    delete session_url, headers: { "Authorization" => "Bearer #{user_session.raw_token}" }

    assert_response :no_content
    assert user_session.reload.revoked_at.present?
  end

  test "logout fails with invalid token" do
    delete session_url, headers: { "Authorization" => "Bearer invalid" }

    assert_response :unauthorized

    body = response.parsed_body
    assert_equal "Unauthorized", body["error"]
  end
end
