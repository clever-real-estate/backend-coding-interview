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
class Photo < ApplicationRecord
  belongs_to :photographer
  has_many :photo_sources

  normalizes :url, with: -> url { url.strip }
  normalizes :alt, with: -> alt { alt&.strip }
  normalizes :avg_color, with: -> avg_color { avg_color&.strip }

  validates :external_id, presence: true, uniqueness: true
  validates :width, presence: true
  validates :height, presence: true
  validates :url, presence: true
end
