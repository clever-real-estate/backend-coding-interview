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
class Photographer < ApplicationRecord
  has_many :photos

  normalizes :name, with: -> name { name.strip }
  normalizes :profile_url, with: -> profile_url { profile_url.strip }

  validates :name, presence: true
  validates :profile_url, presence: true
  validates :external_id, presence: true, uniqueness: true
end
