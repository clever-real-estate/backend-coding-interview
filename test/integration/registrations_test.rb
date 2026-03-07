require "test_helper"

class RegistrationsTest < ActionDispatch::IntegrationTest
  test "creates a user session and returns raw token" do
    payload = {
      user: {
        name: "Jane Doe",
        email: "jane.doe@example.com",
        password: "password123",
        password_confirmation: "password123"
      }
    }

    assert_difference -> { User.count }, 1 do
      assert_difference -> { Session.count }, 1 do
        post registrations_url, params: payload, as: :json
      end
    end

    assert_response :created

    body = response.parsed_body
    raw_token = body.dig("session", "raw_token")

    assert raw_token.present?
    assert_equal "jane.doe@example.com", body.dig("user", "email")

    session = Session.lookup(raw_token)
    assert session.present?
    assert_equal "jane.doe@example.com", session.user.email
  end

  test "returns errors when registration is invalid" do
    payload = {
      user: {
        name: "Jane Doe",
        email: "",
        password: "password123",
        password_confirmation: "password123"
      }
    }

    assert_no_difference -> { User.count } do
      assert_no_difference -> { Session.count } do
        post registrations_url, params: payload, as: :json
      end
    end

    assert_response :unprocessable_entity

    body = response.parsed_body
    assert_includes body.dig("errors", "email"), "can't be blank"
  end
end
