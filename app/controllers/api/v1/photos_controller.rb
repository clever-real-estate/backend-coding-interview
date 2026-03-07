class Api::V1::PhotosController < ApplicationController
  before_action :authenticate_user!

  def index
    query = Api::V1::PhotosQuery.new(params: index_photo_params).call

    render json: {
      photos: query.photos_payload(include_photographer: false, include_sources: false),
      pagination: query.pagination
    }
  end

  def show
    query = Api::V1::PhotosQuery.new(params: show_photo_params, scope: Photo.includes(:photographer, :photo_sources)).call
    photos = query.photos_payload(include_photographer: true, include_sources: true)

    return render_not_found if photos.blank?

    render json: photos[0]
  end

  private

    def index_photo_params
      params.permit(:page, :per_page)
    end

    def show_photo_params
      { id: params.expect(:id) }
    end
end
