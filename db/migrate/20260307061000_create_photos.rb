class CreatePhotos < ActiveRecord::Migration[8.1]
  def change
    create_table :photos do |t|
      t.bigint :external_id, null: false
      t.integer :width, null: false
      t.integer :height, null: false
      t.string :url, null: false
      t.string :avg_color
      t.text :alt
      t.references :photographer, null: false, foreign_key: true

      t.timestamps
    end

    add_index :photos, :external_id, unique: true
  end
end
