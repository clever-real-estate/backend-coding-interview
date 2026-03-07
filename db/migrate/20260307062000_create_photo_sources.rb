class CreatePhotoSources < ActiveRecord::Migration[8.1]
  def change
    create_table :photo_sources do |t|
      t.references :photo, null: false, foreign_key: true
      t.string :size, null: false
      t.string :url, null: false

      t.timestamps
    end

    add_index :photo_sources, [:photo_id, :size], unique: true
  end
end
