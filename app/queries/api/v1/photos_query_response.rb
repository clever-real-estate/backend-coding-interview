class Api::V1::PhotosQueryResponse
  attr_reader :photos, :pagination

  def initialize(photos:, pagination:, include_photographer: false, include_sources: false)
    @photos = photos
    @pagination = pagination
  end

  def photos_payload(include_sources: false, include_photographer: false)
    @photos.map do |photo|
      base = photo_payload(photo)

      base[:photographer] = photographer_payload(photo) if include_photographer
      base[:sources] = sources_payload(photo) if include_sources

      base
    end
  end

  private

    def photo_payload(photo)
      photo.attributes.slice('id', 'external_id', 'width', 'height', 'url', 'avg_color', 'alt')
    end

    def photographer_payload(photo)
      photo.photographer.attributes.slice('id', 'external_id', 'profile_url', 'name')
    end

    def sources_payload(photo)
      photo.photo_sources.each_with_object({}) do |ph_src, src_hash|
        src_hash[ph_src.size] = ph_src.url
      end
    end
end
