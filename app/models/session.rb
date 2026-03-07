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
class Session < ApplicationRecord
  belongs_to :user

  before_validation :generate_token!, on: :create

  attr_reader :raw_token

  scope :active, -> {
    where(revoked_at: nil)
      .where("expires_at IS NULL OR expires_at > ?", Time.current)
  }

  def self.lookup(raw_token)
    active.find_by(token_digest: digest(raw_token))
  end

  def revoke!
    update!(revoked_at: Time.current)
  end

  private

    def self.digest(raw_token)
      OpenSSL::HMAC.hexdigest(
        "SHA256",
        Rails.application.key_generator.generate_key("session-token", 32),
        raw_token
      )
    end

    def generate_token!
      return if token_digest.present?

      @raw_token = SecureRandom.urlsafe_base64(32)
      self.token_digest = self.class.digest(@raw_token)
    end
end
