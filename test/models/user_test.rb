# == Schema Information
#
# Table name: users
#
#  id              :bigint           not null, primary key
#  email           :string           not null
#  name            :string           not null
#  password_digest :string           not null
#  created_at      :datetime         not null
#  updated_at      :datetime         not null
#
# Indexes
#
#  index_users_on_email  (email) UNIQUE
#
require "test_helper"

class UserTest < ActiveSupport::TestCase
  def build_user(overrides = {})
    defaults = {
      name: "Test User",
      email: "test@example.com",
      password: "password123",
      password_confirmation: "password123"
    }
    User.new(defaults.merge(overrides))
  end

  test "valid with required attributes" do
    user = build_user

    assert user.valid?
  end

  test "requires a name" do
    user = build_user(name: "   ")

    assert_not user.valid?
    assert_includes user.errors[:name], "can't be blank"
  end

  test "requires an email" do
    user = build_user(email: "   ")

    assert_not user.valid?
    assert_includes user.errors[:email], "can't be blank"
  end

  test "requires a properly formatted email" do
    user = build_user(email: "not-an-email")

    assert_not user.valid?
    assert_includes user.errors[:email], "is invalid"
  end

  test "enforces unique email case-insensitively" do
    build_user(email: "user@example.com").save!
    user = build_user(email: "USER@EXAMPLE.COM")

    assert_not user.valid?
    assert_includes user.errors[:email], "has already been taken"
  end

  test "normalizes name and email" do
    user = build_user(name: "  Jane Doe  ", email: "  JANE@Example.com ")

    user.save!

    assert_equal "Jane Doe", user.name
    assert_equal "jane@example.com", user.email
  end

  test "enforces minimum password length" do
    user = build_user(password: "short", password_confirmation: "short")

    assert_not user.valid?
    assert_includes user.errors[:password], "is too short (minimum is 8 characters)"
  end
end
