require "test_helper"

class Api::V1::PhotosQueryResponseTest < ActiveSupport::TestCase
  test "photos_payload returns base attributes" do
    photo = photos(:photo_21751820)
    response = Api::V1::PhotosQueryResponse.new(photos: Photo.where(id: photo.id), pagination: {})

    payload = response.photos_payload
    assert_equal 1, payload.size

    base = payload.first
    assert_equal photo.id, base["id"]
    assert_equal photo.external_id, base["external_id"]
    assert_equal photo.width, base["width"]
    assert_equal photo.height, base["height"]
    assert_equal photo.url, base["url"]
    assert_equal photo.avg_color, base["avg_color"]
    assert_equal photo.alt, base["alt"]
  end

  test "photos_payload includes photographer when requested" do
    photo = photos(:photo_21751820)
    response = Api::V1::PhotosQueryResponse.new(photos: Photo.includes(:photographer).where(id: photo.id), pagination: {})

    payload = response.photos_payload(include_photographer: true)
    photographer = payload.first[:photographer]

    assert_equal photo.photographer.external_id, photographer["external_id"]
    assert_equal photo.photographer.profile_url, photographer["profile_url"]
    assert_equal photo.photographer.name, photographer["name"]
  end

  test "photos_payload includes sources when requested" do
    photo = photos(:photo_21751820)
    response = Api::V1::PhotosQueryResponse.new(photos: Photo.includes(:photo_sources).where(id: photo.id), pagination: {})

    payload = response.photos_payload(include_sources: true)
    sources = payload.first[:sources]

    assert sources.key?("original")
    assert_equal photo.photo_sources.find_by(size: "original").url, sources["original"]
  end

  test "photos_payload omits photographer and sources by default" do
    photo = photos(:photo_21751820)
    response = Api::V1::PhotosQueryResponse.new(photos: Photo.where(id: photo.id), pagination: {})

    payload = response.photos_payload
    assert_nil payload.first[:photographer]
    assert_nil payload.first[:sources]
  end
end
