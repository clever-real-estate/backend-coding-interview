require "test_helper"

class Api::V1::PhotosQueryTest < ActiveSupport::TestCase
  def call_query(params = {})
    Api::V1::PhotosQuery.new(params: params).call
  end

  test "returns photos with default pagination" do
    result = call_query

    assert_equal Photo.count, result.photos.size
    assert_equal 1, result.pagination[:page]
    assert_equal Api::V1::PhotosQuery::DEFAULT_PER_PAGE, result.pagination[:per_page]
    assert_equal 1, result.pagination[:total_pages]
    assert_equal Photo.count, result.pagination[:total_count]
  end

  test "clamps page to 1 and per_page to max" do
    result = call_query(page: 0, per_page: 999)

    assert_equal 1, result.pagination[:page]
    assert_equal Api::V1::PhotosQuery::MAX_PER_PAGE, result.pagination[:per_page]
  end

  test "orders by id asc" do
    result = call_query(per_page: 3)

    expected_ids = Photo.order(:id).limit(3).pluck(:id)
    assert_equal expected_ids, result.photos.map(&:id)
  end

  test "applies pagination offset" do
    result = call_query(per_page: 2, page: 2)

    expected_ids = Photo.order(:id).offset(2).limit(2).pluck(:id)
    assert_equal expected_ids, result.photos.map(&:id)
  end

  test "filters by id when provided" do
    photo = photos(:photo_21751820)
    result = call_query(id: photo.id)

    assert_equal 1, result.photos.size
    assert_equal photo.id, result.photos.first.id
    assert_equal 1, result.pagination[:total_count]
  end
end
