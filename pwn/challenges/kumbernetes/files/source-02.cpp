grpc::Status NodePublishVolume(grpc::ServerContext *,
                               const csins::NodePublishVolumeRequest *req,
                               csins::NodePublishVolumeResponse *) override {
    std::lock_guard<std::mutex> lk(g_mu);
    auto e = g_catalog.find(req->volume_id());
    if (e == g_catalog.end()) {
        return grpc::Status(grpc::StatusCode::NOT_FOUND, "volume unavailable");
    }

    auto vc = req->volume_context();
    auto sp = vc.find("subPath");
    std::string raw = sp == vc.end() ? e->second : e->second + "/" + sp->second;

    char resolved[PATH_MAX];
    if (!realpath(raw.c_str(), resolved)) {
        return grpc::Status(grpc::StatusCode::NOT_FOUND, "volume unavailable");
    }
    if (!inside_root(e->second, resolved)) {
        return grpc::Status(grpc::StatusCode::PERMISSION_DENIED, "volume unavailable");
    }

    logf("resolved=%s source=%s", resolved, raw.c_str());

    return mount_bind(raw, req->target_path());
}
