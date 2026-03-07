class CreatePhotographers < ActiveRecord::Migration[8.1]
  def change
    create_table :photographers do |t|
      t.string :name, null: false
      t.string :profile_url, null: false
      t.bigint :external_id, null: false

      t.timestamps
    end

    add_index :photographers, :external_id, unique: true
  end
end
