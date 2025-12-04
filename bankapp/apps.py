from django.apps import AppConfig
import os
import shutil


class BankappConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'bankapp'

    def ready(self):
        """At startup, if a trained model exists under ml/outputs, copy it into the app folder as bankapp/model.joblib.

        This makes it easier for the app to load the model from the package path in production or when packaging the app.
        """
        try:
            base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            src = os.path.join(base, 'ml', 'outputs', 'model.joblib')
            dest_dir = os.path.dirname(os.path.abspath(__file__))
            dest = os.path.join(dest_dir, 'model.joblib')
            if os.path.exists(src) and not os.path.exists(dest):
                # copy the model file
                shutil.copyfile(src, dest)
        except Exception:
            # don't raise during startup; if copying fails, the view will fallback to other locations
            pass
