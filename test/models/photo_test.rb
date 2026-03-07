# == Schema Information
#
# Table name: photos
#
#  id              :bigint           not null, primary key
#  alt             :text
#  avg_color       :string
#  height          :integer          not null
#  url             :string           not null
#  width           :integer          not null
#  created_at      :datetime         not null
#  updated_at      :datetime         not null
#  external_id     :bigint           not null
#  photographer_id :bigint           not null
#
# Indexes
#
#  index_photos_on_external_id      (external_id) UNIQUE
#  index_photos_on_photographer_id  (photographer_id)
#
# Foreign Keys
#
#  fk_rails_...  (photographer_id => photographers.id)
#
require "test_helper"

class PhotoTest < ActiveSupport::TestCase
  def build_photographer(overrides = {})
    defaults = {
      name: "Test Photographer",
      profile_url: "https://www.pexels.com/@test-photographer",
      external_id: SecureRandom.random_number(1_000_000_000)
    }

    Photographer.create!(defaults.merge(overrides))
  end

  def build_photo(overrides = {})
    defaults = {
      external_id: 12345,
      width: 1920,
      height: 1080,
      url: "https://images.pexels.com/photos/12345/example.jpeg",
      avg_color: "#FFFFFF",
      alt: "A sample photo",
      photographer: build_photographer
    }

    Photo.new(defaults.merge(overrides))
  end

  test "valid with required attributes" do
    photo = build_photo

    assert photo.valid?
  end

  test "requires an external_id" do
    photo = build_photo(external_id: nil)

    assert_not photo.valid?
    assert_includes photo.errors[:external_id], "can't be blank"
  end

  test "requires width" do
    photo = build_photo(width: nil)

    assert_not photo.valid?
    assert_includes photo.errors[:width], "can't be blank"
  end

  test "requires height" do
    photo = build_photo(height: nil)

    assert_not photo.valid?
    assert_includes photo.errors[:height], "can't be blank"
  end

  test "requires url" do
    photo = build_photo(url: "   ")

    assert_not photo.valid?
    assert_includes photo.errors[:url], "can't be blank"
  end

  test "requires a photographer" do
    photo = build_photo(photographer: nil)

    assert_not photo.valid?
    assert_includes photo.errors[:photographer], "must exist"
  end

  test "enforces unique external_id" do
    photographer = build_photographer
    build_photo(external_id: 999, photographer: photographer).save!
    photo = build_photo(external_id: 999, photographer: photographer)

    assert_not photo.valid?
    assert_includes photo.errors[:external_id], "has already been taken"
  end

  test "normalizes url, alt, and avg_color" do
    photo = build_photo(
      url: "  https://example.com/photo.jpg  ",
      alt: "  Sample alt  ",
      avg_color: "  #abc123  "
    )

    photo.save!

    assert_equal "https://example.com/photo.jpg", photo.url
    assert_equal "Sample alt", photo.alt
    assert_equal "#abc123", photo.avg_color
  end
end
