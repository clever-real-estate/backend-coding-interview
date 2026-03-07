# This file is auto-generated from the current state of the database. Instead
# of editing this file, please use the migrations feature of Active Record to
# incrementally modify your database, and then regenerate this schema definition.
#
# This file is the source Rails uses to define your schema when running `bin/rails
# db:schema:load`. When creating a new database, `bin/rails db:schema:load` tends to
# be faster and is potentially less error prone than running all of your
# migrations from scratch. Old migrations may fail to apply correctly if those
# migrations use external dependencies or application code.
#
# It's strongly recommended that you check this file into your version control system.

ActiveRecord::Schema[8.1].define(version: 2026_03_07_062000) do
  # These are extensions that must be enabled in order to support this database
  enable_extension "pg_catalog.plpgsql"

  create_table "photo_sources", force: :cascade do |t|
    t.datetime "created_at", null: false
    t.bigint "photo_id", null: false
    t.string "size", null: false
    t.datetime "updated_at", null: false
    t.string "url", null: false
    t.index ["photo_id", "size"], name: "index_photo_sources_on_photo_id_and_size", unique: true
    t.index ["photo_id"], name: "index_photo_sources_on_photo_id"
  end

  create_table "photographers", force: :cascade do |t|
    t.datetime "created_at", null: false
    t.bigint "external_id", null: false
    t.string "name", null: false
    t.string "profile_url", null: false
    t.datetime "updated_at", null: false
    t.index ["external_id"], name: "index_photographers_on_external_id", unique: true
  end

  create_table "photos", force: :cascade do |t|
    t.text "alt"
    t.string "avg_color"
    t.datetime "created_at", null: false
    t.bigint "external_id", null: false
    t.integer "height", null: false
    t.bigint "photographer_id", null: false
    t.datetime "updated_at", null: false
    t.string "url", null: false
    t.integer "width", null: false
    t.index ["external_id"], name: "index_photos_on_external_id", unique: true
    t.index ["photographer_id"], name: "index_photos_on_photographer_id"
  end

  create_table "sessions", force: :cascade do |t|
    t.datetime "created_at", null: false
    t.datetime "expires_at"
    t.datetime "last_used_at"
    t.datetime "revoked_at"
    t.string "token_digest", null: false
    t.datetime "updated_at", null: false
    t.bigint "user_id", null: false
    t.index ["token_digest"], name: "index_sessions_on_token_digest", unique: true
    t.index ["user_id"], name: "index_sessions_on_user_id"
  end

  create_table "users", force: :cascade do |t|
    t.datetime "created_at", null: false
    t.string "email", null: false
    t.string "name", null: false
    t.string "password_digest", null: false
    t.datetime "updated_at", null: false
    t.index ["email"], name: "index_users_on_email", unique: true
  end

  add_foreign_key "photo_sources", "photos"
  add_foreign_key "photos", "photographers"
  add_foreign_key "sessions", "users"
end
