require "test_helper"

class Api::V1::PhotosTest < ActionDispatch::IntegrationTest
  setup do
    @user = users(:test_joe)
    @session = @user.sessions.create!
    @auth_headers = { "Authorization" => "Bearer #{@session.raw_token}" }
    @photo = photos(:photo_21751820)
  end

  test "index requires authentication" do
    get api_v1_photos_path
    assert_response :unauthorized
  end

  test "index returns photos and pagination" do
    get api_v1_photos_path, headers: @auth_headers
    assert_response :success

    body = JSON.parse(response.body)
    assert body["photos"].is_a?(Array)
    assert body["photos"].any?
    assert body["pagination"].is_a?(Hash)
    assert body["pagination"].key?("total_count")
  end

  test "index omits photographer and sources" do
    get api_v1_photos_path, headers: @auth_headers
    assert_response :success

    photo = JSON.parse(response.body)["photos"].first
    refute photo.key?("photographer")
    refute photo.key?("sources")
  end

  test "show returns a photo with photographer and sources" do
    get api_v1_photo_path(@photo.id), headers: @auth_headers
    assert_response :success

    photo = JSON.parse(response.body)
    assert photo.key?("photographer")
    assert photo.key?("sources")
  end

  test "show returns not found for missing photo" do
    get api_v1_photo_path(0), headers: @auth_headers
    assert_response :not_found
  end
end
