require "csv"

# This file should ensure the existence of records required to run the application in every environment (production,
# development, test). The code here should be idempotent so that it can be executed at any point in every environment.
# The data can then be loaded with the bin/rails db:seed command (or created alongside the database with db:setup).

csv_path = Rails.root.join("db", "photos.csv")

source_sizes = %w[original large2x large medium small portrait landscape tiny].freeze

CSV.foreach(csv_path, headers: true) do |row|
  photographer = Photographer.find_or_initialize_by(external_id: row["photographer_id"])
  photographer.assign_attributes(
    name: row["photographer"],
    profile_url: row["photographer_url"]
  )
  photographer.save!

  photo = Photo.find_or_initialize_by(external_id: row["id"])
  photo.assign_attributes(
    width: row["width"],
    height: row["height"],
    url: row["url"],
    avg_color: row["avg_color"],
    alt: row["alt"],
    photographer: photographer
  )
  photo.save!

  source_sizes.each do |size|
    url = row["src.#{size}"]
    next if url.blank?

    source = PhotoSource.find_or_initialize_by(photo: photo, size: size)
    source.url = url
    source.save!
  end
end
