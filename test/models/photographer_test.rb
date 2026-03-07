# == Schema Information
#
# Table name: photographers
#
#  id          :bigint           not null, primary key
#  name        :string           not null
#  profile_url :string           not null
#  created_at  :datetime         not null
#  updated_at  :datetime         not null
#  external_id :bigint           not null
#
# Indexes
#
#  index_photographers_on_external_id  (external_id) UNIQUE
#
require "test_helper"

class PhotographerTest < ActiveSupport::TestCase
  def build_photographer(overrides = {})
    defaults = {
      name: "Test Photographer",
      profile_url: "https://www.pexels.com/@test-photographer",
      external_id: 12345
    }

    Photographer.new(defaults.merge(overrides))
  end

  test "valid with required attributes" do
    photographer = build_photographer

    assert photographer.valid?
  end

  test "requires a name" do
    photographer = build_photographer(name: "   ")

    assert_not photographer.valid?
    assert_includes photographer.errors[:name], "can't be blank"
  end

  test "requires a profile_url" do
    photographer = build_photographer(profile_url: "   ")

    assert_not photographer.valid?
    assert_includes photographer.errors[:profile_url], "can't be blank"
  end

  test "requires an external_id" do
    photographer = build_photographer(external_id: nil)

    assert_not photographer.valid?
    assert_includes photographer.errors[:external_id], "can't be blank"
  end

  test "enforces unique external_id" do
    build_photographer(external_id: 999).save!
    photographer = build_photographer(external_id: 999)

    assert_not photographer.valid?
    assert_includes photographer.errors[:external_id], "has already been taken"
  end

  test "normalizes name and profile_url" do
    photographer = build_photographer(
      name: "  Jane Doe  ",
      profile_url: "  https://example.com/jane  "
    )

    photographer.save!

    assert_equal "Jane Doe", photographer.name
    assert_equal "https://example.com/jane", photographer.profile_url
  end
end
