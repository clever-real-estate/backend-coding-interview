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
class PhotoSource < ApplicationRecord
  belongs_to :photo

  normalizes :url, with: -> url { url.strip }
  normalizes :size, with: -> size { size.strip.downcase }

  enum :size, {
    original: "original",
    large2x: "large2x",
    large: "large",
    medium: "medium",
    small: "small",
    portrait: "portrait",
    landscape: "landscape",
    tiny: "tiny"
  }, prefix: true

  validates :size, presence: true
  validates :url, presence: true
  validates :photo_id, presence: true
  validates :size, uniqueness: { scope: :photo_id }
end
