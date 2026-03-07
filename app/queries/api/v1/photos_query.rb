class Api::V1::PhotosQuery
  DEFAULT_PER_PAGE = 25
  MAX_PER_PAGE = 100

  def initialize(params:, scope: Photo.all)
    @scope = scope
    @params = params
    @per_page = normalized_per_page(@params[:per_page])
    @page = normalized_page(@params[:page])
    @offset = ((@page - 1) * @per_page)
  end

  def call
    @scope = @scope.where(id: @params[:id]) if @params[:id].present?

    @total_count = @scope.count

    @scope = @scope.order(:id).limit(@per_page).offset(@offset)

    Api::V1::PhotosQueryResponse.new(
      photos: @scope,
      pagination: pagination_payload
    )
  end

  private

    def normalized_page(value)
      value.to_i > 1 ? value.to_i : 1
    end

    def normalized_per_page(value)
      return DEFAULT_PER_PAGE unless value.present?

      value.to_i.clamp(1, MAX_PER_PAGE)
    end

    def pagination_payload
      total_pages = (@total_count.to_f / @per_page).ceil

      {
        page: @page,
        per_page: @per_page,
        total_pages: total_pages,
        total_count: @total_count
      }
    end
end
