package com.hexaaether.game;

import android.os.Bundle;
import androidx.core.splashscreen.SplashScreen;
import com.getcapacitor.BridgeActivity;

public class MainActivity extends BridgeActivity {
    @Override
    public void onCreate(Bundle savedInstanceState) {
        SplashScreen.installSplashScreen(this);
        super.onCreate(savedInstanceState);
        // 기기의 글자 크기 설정이 전투 화면 배치를 깨뜨리지 않게 고정
        getBridge().getWebView().getSettings().setTextZoom(100);
    }
}
