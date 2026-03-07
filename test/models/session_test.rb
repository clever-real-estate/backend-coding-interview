# == Schema Information
#
# Table name: sessions
#
#  id           :bigint           not null, primary key
#  expires_at   :datetime
#  last_used_at :datetime
#  revoked_at   :datetime
#  token_digest :string           not null
#  created_at   :datetime         not null
#  updated_at   :datetime         not null
#  user_id      :bigint           not null
#
# Indexes
#
#  index_sessions_on_token_digest  (token_digest) UNIQUE
#  index_sessions_on_user_id       (user_id)
#
# Foreign Keys
#
#  fk_rails_...  (user_id => users.id)
#
require "test_helper"

class SessionTest < ActiveSupport::TestCase
  def create_user(overrides = {})
    defaults = {
      name: "Test User",
      email: "user-#{SecureRandom.hex(4)}@example.com",
      password: "password123",
      password_confirmation: "password123"
    }

    User.create!(defaults.merge(overrides))
  end

  test "generates token digest and raw token on create" do
    user = create_user
    session = Session.create!(user: user)

    assert session.token_digest.present?
    assert session.raw_token.present?
  end

  test "active scope excludes revoked and expired sessions" do
    user = create_user

    active = Session.create!(user: user, expires_at: 1.hour.from_now)
    revoked = Session.create!(user: user, expires_at: 1.hour.from_now, revoked_at: Time.current)
    expired = Session.create!(user: user, expires_at: 1.hour.ago)

    assert_includes Session.active, active
    assert_not_includes Session.active, revoked
    assert_not_includes Session.active, expired
  end

  test "lookup finds active sessions by raw token" do
    user = create_user
    session = Session.create!(user: user)

    assert_equal session, Session.lookup(session.raw_token)
  end

  test "lookup ignores revoked sessions" do
    user = create_user
    session = Session.create!(user: user)

    session.revoke!

    assert_nil Session.lookup(session.raw_token)
  end

  test "revoke! sets revoked_at" do
    user = create_user
    session = Session.create!(user: user)

    assert_nil session.revoked_at

    session.revoke!

    assert session.revoked_at.present?
  end

end
