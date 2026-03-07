# == Schema Information
#
# Table name: photo_sources
#
#  id         :bigint           not null, primary key
#  size       :string           not null
#  url        :string           not null
#  created_at :datetime         not null
#  updated_at :datetime         not null
#  photo_id   :bigint           not null
#
# Indexes
#
#  index_photo_sources_on_photo_id           (photo_id)
#  index_photo_sources_on_photo_id_and_size  (photo_id,size) UNIQUE
#
# Foreign Keys
#
#  fk_rails_...  (photo_id => photos.id)
#
require "test_helper"

class PhotoSourceTest < ActiveSupport::TestCase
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
      external_id: SecureRandom.random_number(1_000_000_000),
      width: 1920,
      height: 1080,
      url: "https://images.pexels.com/photos/12345/example.jpeg",
      avg_color: "#FFFFFF",
      alt: "A sample photo",
      photographer: build_photographer
    }

    Photo.create!(defaults.merge(overrides))
  end

  def build_photo_source(overrides = {})
    defaults = {
      photo: build_photo,
      size: "large",
      url: "https://images.pexels.com/photos/12345/example.jpeg?auto=compress&h=650"
    }

    PhotoSource.new(defaults.merge(overrides))
  end

  test "valid with required attributes" do
    photo_source = build_photo_source

    assert photo_source.valid?
  end

  test "requires a photo" do
    photo_source = build_photo_source(photo: nil)

    assert_not photo_source.valid?
    assert_includes photo_source.errors[:photo], "must exist"
  end

  test "requires size" do
    photo_source = build_photo_source(size: nil)

    assert_not photo_source.valid?
    assert_includes photo_source.errors[:size], "can't be blank"
  end

  test "requires url" do
    photo_source = build_photo_source(url: "   ")

    assert_not photo_source.valid?
    assert_includes photo_source.errors[:url], "can't be blank"
  end

  test "enforces unique size per photo" do
    photo = build_photo
    PhotoSource.create!(photo: photo, size: "large", url: "https://example.com/large.jpg")
    photo_source = build_photo_source(photo: photo, size: "large")

    assert_not photo_source.valid?
    assert_includes photo_source.errors[:size], "has already been taken"
  end

  test "normalizes url" do
    photo_source = build_photo_source(
      size: "large",
      url: "  https://example.com/large.jpg  "
    )

    photo_source.save!

    assert_equal "large", photo_source.size
    assert_equal "https://example.com/large.jpg", photo_source.url
  end

  test "rejects unknown sizes" do
    assert_raises(ArgumentError) do
      build_photo_source(size: "  LARGE  ")
    end
  end
end
